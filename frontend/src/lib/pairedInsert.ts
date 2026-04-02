import type { ImportPreviewResponse, InsertRow } from '../types/primer';

type ParsedInsert = {
  insert_name: string;
  sequence: string;
  orientation: '+' | '-';
};

type ParsedGroup = {
  groupName: string;
  entries: ParsedInsert[];
};

const HEADER_NAMES = new Set(['name', 'insert_name']);
const HEADER_SEQUENCES = new Set(['sequence', 'seq']);
const HEADER_ORIENTATIONS = new Set(['orientation', 'dir', 'direction']);

const FORWARD_ORIENTATIONS = new Set([
  '+',
  'plus',
  'forward',
  '5to3',
  "5'to3'",
  '5’-3’',
  "5'-3'",
  '5→3',
  '5’-to-3’',
]);

const REVERSE_ORIENTATIONS = new Set([
  '-',
  'minus',
  'reverse',
  '3to5',
  "3'to5'",
  '3’-5’',
  "3'-5'",
  '3→5',
  '3’-to-5’',
]);

function sanitizeSequence(sequence: string): string {
  const normalized = sequence.replace(/\s+/g, '').toUpperCase();
  if (!normalized) {
    throw new Error('序列不能为空');
  }
  const invalid = [...new Set(normalized.replace(/[ATCG]/g, '').split('').filter(Boolean))].sort();
  if (invalid.length) {
    throw new Error(`序列包含非法字符: ${invalid.join('')}`);
  }
  return normalized;
}

function normalizeOrientation(value?: string): '+' | '-' {
  const normalized = value?.trim().toLowerCase() ?? '';
  if (!normalized) {
    return '+';
  }
  if (FORWARD_ORIENTATIONS.has(normalized)) {
    return '+';
  }
  if (REVERSE_ORIENTATIONS.has(normalized)) {
    return '-';
  }
  throw new Error(`orientation 不合法: ${value}`);
}

function splitLine(rawLine: string): [string, string, string?] | null {
  const line = rawLine.trim();
  if (!line) {
    return null;
  }

  const parts = line.includes('\t')
    ? line.split('\t').map((part) => part.trim()).filter(Boolean)
    : line.split(',').map((part) => part.trim()).filter(Boolean);

  if (!parts.length) {
    return null;
  }

  const normalized = parts.map((part) => part.toLowerCase());
  if (normalized.length >= 2 && HEADER_NAMES.has(normalized[0]) && HEADER_SEQUENCES.has(normalized[1])) {
    return null;
  }
  if (normalized.length >= 3 && HEADER_ORIENTATIONS.has(normalized[2])) {
    return null;
  }

  if (parts.length >= 3) {
    return [parts[0], parts[1], parts[2]];
  }
  if (parts.length >= 2) {
    return [parts[0], parts[1]];
  }
  throw new Error('每行至少需要 name 和 sequence 两列');
}

export function parsePairedGroupText(groupName: string, text: string): ParsedGroup {
  const entries: ParsedInsert[] = [];

  text.split(/\r?\n/).forEach((rawLine, index) => {
    const parsed = splitLine(rawLine);
    if (!parsed) {
      return;
    }

    const [insert_name, sequence, orientation] = parsed;
    if (!insert_name) {
      throw new Error(`${groupName} 第 ${index + 1} 行缺少 insert 名称`);
    }

    entries.push({
      insert_name,
      sequence: sanitizeSequence(sequence),
      orientation: normalizeOrientation(orientation),
    });
  });

  return { groupName, entries };
}

export function buildPairedRows(backboneName: string, groups: ParsedGroup[]): ImportPreviewResponse {
  const normalizedBackboneName = backboneName.trim() || 'paired_construct';
  const nonEmptyGroups = groups.filter((group) => group.entries.length > 0);

  if (!nonEmptyGroups.length) {
    throw new Error('请至少填写一组 insert');
  }

  if (nonEmptyGroups.length < groups.length) {
    const emptyGroups = groups.filter((group) => group.entries.length === 0).map((group) => group.groupName);
    throw new Error(`以下分组为空: ${emptyGroups.join('、')}`);
  }

  const expectedCount = nonEmptyGroups[0].entries.length;
  const mismatchedGroups = nonEmptyGroups.filter((group) => group.entries.length !== expectedCount);
  if (mismatchedGroups.length) {
    const summary = nonEmptyGroups.map((group) => `${group.groupName}=${group.entries.length}`).join('，');
    throw new Error(`分组配对模式要求每组 insert 数量一致，当前 ${summary}`);
  }

  const rows: InsertRow[] = [];
  for (let index = 0; index < expectedCount; index += 1) {
    const constructName = `${normalizedBackboneName}--${nonEmptyGroups.map((group) => group.entries[index].insert_name).join('--')}`;
    const groupId = `G${index + 1}`;

    nonEmptyGroups.forEach((group, groupIndex) => {
      const entry = group.entries[index];
      rows.push({
        construct_name: constructName,
        group_id: groupId,
        insert_name: entry.insert_name,
        order: groupIndex + 1,
        sequence: entry.sequence,
        orientation: entry.orientation,
      });
    });
  }

  return {
    preview_rows: rows.map((row, rowIndex) => ({
      row_number: rowIndex + 1,
      construct_name: row.construct_name,
      group_id: row.group_id,
      insert_name: row.insert_name,
      order: row.order,
      orientation: row.orientation,
      sequence_length: row.sequence.length,
    })),
    groups: rows.map((row) => row.group_id).filter((groupId, index, all) => all.indexOf(groupId) === index),
    warnings: [],
    rows,
  };
}
