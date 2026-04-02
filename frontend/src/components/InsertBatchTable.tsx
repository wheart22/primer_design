import type { CSSProperties } from 'react';
import type { ImportPreviewResponse, InsertRow } from '../types/primer';

type InsertBatchTableProps = {
  rows: InsertRow[];
  preview: ImportPreviewResponse | null;
  modeLabel: string;
};

export function InsertBatchTable({ rows, preview, modeLabel }: InsertBatchTableProps) {
  return (
    <section style={sectionStyle}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
        <h2 style={{ margin: 0, fontSize: 20 }}>Insert 预览</h2>
        <div style={{ display: 'flex', gap: 12, color: '#475569', flexWrap: 'wrap' }}>
          <span>{modeLabel}</span>
          <span>共 {rows.length} 条</span>
          <span>构建 {new Set(rows.map((row) => row.group_id)).size} 个</span>
        </div>
      </div>
      {preview?.warnings.length ? (
        <ul style={warningListStyle}>
          {preview.warnings.map((warning) => (
            <li key={warning}>{warning}</li>
          ))}
        </ul>
      ) : null}
      <div style={{ overflowX: 'auto' }}>
        <table style={tableStyle}>
          <thead>
            <tr>
              <th>construct</th>
              <th>group</th>
              <th>insert</th>
              <th>order</th>
              <th>orientation</th>
              <th>长度</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row, index) => (
              <tr key={`${row.group_id}-${row.insert_name}-${index}`}>
                <td>{row.construct_name}</td>
                <td>{row.group_id}</td>
                <td>{row.insert_name}</td>
                <td>{row.order}</td>
                <td>{row.orientation === '+' ? '5′→3′' : '3′→5′'}</td>
                <td>{row.sequence.length}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

const sectionStyle: CSSProperties = {
  display: 'grid',
  gap: 16,
  padding: 22,
  background: 'rgba(255,255,255,0.92)',
  borderRadius: 20,
  border: '1px solid rgba(148, 163, 184, 0.14)',
  boxShadow: '0 18px 44px rgba(15, 23, 42, 0.08)',
};

const tableStyle: CSSProperties = {
  width: '100%',
  borderCollapse: 'separate',
  borderSpacing: 0,
  overflow: 'hidden',
  borderRadius: 16,
};

const warningListStyle: CSSProperties = {
  margin: 0,
  padding: '12px 16px 12px 32px',
  color: '#b45309',
  background: '#fff7ed',
  borderRadius: 14,
  border: '1px solid #fed7aa',
};
