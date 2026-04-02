import type { CSSProperties } from 'react';
import type { PrimerResult } from '../types/primer';

type ResultTableProps = {
  results: PrimerResult[];
};

export function ResultTable({ results }: ResultTableProps) {
  return (
    <section style={sectionStyle}>
      <h2 style={{ margin: 0, fontSize: 20 }}>引物结果</h2>
      <div style={{ overflowX: 'auto' }}>
        <table style={tableStyle}>
          <thead>
            <tr>
              <th>construct</th>
              <th>group</th>
              <th>类型</th>
              <th>目标</th>
              <th>insert</th>
              <th>primer</th>
              <th>序列</th>
              <th>退火区</th>
              <th>同源臂</th>
              <th>GC%</th>
              <th>Tm</th>
              <th>warnings</th>
            </tr>
          </thead>
          <tbody>
            {results.map((result, index) => (
              <tr key={`${result.construct_name}-${result.group_id}-${result.primer_name}-${index}`}>
                <td>{result.construct_name}</td>
                <td>{result.group_id}</td>
                <td>{result.template_type}</td>
                <td>{result.primer_target}</td>
                <td>{result.insert_name}</td>
                <td>{result.primer_name}</td>
                <td style={sequenceCellStyle}>{result.full_primer_sequence}</td>
                <td style={sequenceCellStyle}>{result.anneal_sequence}</td>
                <td style={sequenceCellStyle}>{result.homology_arm_sequence}</td>
                <td>{result.gc_percent}</td>
                <td>{result.tm}</td>
                <td>{result.warnings.join('；')}</td>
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

const sequenceCellStyle: CSSProperties = {
  maxWidth: 280,
  wordBreak: 'break-all',
  fontFamily: 'ui-monospace, SFMono-Regular, Consolas, monospace',
  color: '#0f172a',
};
