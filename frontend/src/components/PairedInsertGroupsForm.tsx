import type { CSSProperties } from 'react';

type GroupInput = {
  key: string;
  label: string;
  value: string;
};

type PairedInsertGroupsFormProps = {
  groups: GroupInput[];
  loading: boolean;
  onGroupChange: (key: string, value: string) => void;
  onPreview: () => void;
};

export function PairedInsertGroupsForm({ groups, loading, onGroupChange, onPreview }: PairedInsertGroupsFormProps) {
  return (
    <div style={{ display: 'grid', gap: 16 }}>
      <div style={{ display: 'grid', gap: 8 }}>
        <span style={{ color: '#475569' }}>
          每组每行填写 name + sequence，可选第三列 orientation。系统会按索引一一配对生成构建，例如 A1 只会匹配 B1。
        </span>
      </div>

      <div style={gridStyle}>
        {groups.map((group) => (
          <label key={group.key} style={fieldStyle}>
            <span>{group.label}</span>
            <textarea
              rows={10}
              value={group.value}
              onChange={(event) => onGroupChange(group.key, event.target.value)}
              placeholder={`name\tsequence\n${group.label}1\tATGCATGCATGC\n${group.label}2\tGGCCGGCCGGCC`}
            />
          </label>
        ))}
      </div>

      <div style={{ display: 'flex', gap: 12, alignItems: 'center', flexWrap: 'wrap' }}>
        <span style={{ color: '#475569' }}>要求各组条目数一致，默认方向：5′→3′（+）</span>
        <button type="button" onClick={onPreview} disabled={loading || groups.every((group) => !group.value.trim())}>
          {loading ? '处理中...' : '生成预览'}
        </button>
      </div>
    </div>
  );
}

const gridStyle: CSSProperties = {
  display: 'grid',
  gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))',
  gap: 16,
};

const fieldStyle: CSSProperties = {
  display: 'grid',
  gap: 8,
  color: '#334155',
};
