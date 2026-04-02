import type { CSSProperties } from 'react';
import { useMemo, useState } from 'react';

import { designPrimers, exportPrimers, exportPrimersForSnapGene, previewImport, previewPaste } from '../api/primerDesign';
import { BackboneForm } from '../components/BackboneForm';
import { FileUpload } from '../components/FileUpload';
import { InsertBatchTable } from '../components/InsertBatchTable';
import { PairedInsertGroupsForm } from '../components/PairedInsertGroupsForm';
import { ResultTable } from '../components/ResultTable';
import { buildPairedRows, parsePairedGroupText } from '../lib/pairedInsert';
import type {
  AssemblyMode,
  ImportPreviewResponse,
  InputMode,
  InsertRow,
  PrimerDesignResponse,
  PrimerSettings,
} from '../types/primer';

const defaultSettings: PrimerSettings = {
  insert_min_anneal_length: 18,
  backbone_min_anneal_length: 18,
  max_anneal_length: 30,
  target_tm_min: 58,
  target_tm_max: 65,
  max_tm_delta: 2,
  min_gc_percent: 40,
  max_gc_percent: 60,
  homology_length: 20,
};

const defaultBackbone = {
  name: 'pUC57-demo',
  sequence:
    'ATGCGTACGTTAGCTAGCTAGGCTAACCGGTTAGCGATCGATGCTAGCTAGGATCCGGTACCGATCGTAGCTAGCTAACCGGTTAAGCTTGGATCCATCGATCGGATCCTAGGCTA',
};

export function PrimerDesignPage() {
  const [backbone, setBackbone] = useState(defaultBackbone);
  const [settings, setSettings] = useState(defaultSettings);
  const [rows, setRows] = useState<InsertRow[]>([]);
  const [preview, setPreview] = useState<ImportPreviewResponse | null>(null);
  const [designResult, setDesignResult] = useState<PrimerDesignResponse | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [inputMode, setInputMode] = useState<InputMode>('upload');
  const [assemblyMode, setAssemblyMode] = useState<AssemblyMode>('separate');
  const [pasteText, setPasteText] = useState('');
  const [pairedGroups, setPairedGroups] = useState([
    { key: 'A', label: 'A 组 insert', value: '' },
    { key: 'B', label: 'B 组 insert', value: '' },
  ]);

  const payload = useMemo(
    () => ({
      backbone,
      inserts: rows,
      settings,
    }),
    [backbone, rows, settings],
  );

  const resetResults = () => {
    setDesignResult(null);
    setError('');
  };

  const handleFileSelect = async (file: File) => {
    resetResults();
    setLoading(true);
    try {
      const previewResponse = await previewImport(file, assemblyMode);
      setPreview(previewResponse);
      setRows(previewResponse.rows);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : '导入失败');
    } finally {
      setLoading(false);
    }
  };

  const handlePastePreview = async () => {
    resetResults();
    setLoading(true);
    try {
      const previewResponse = await previewPaste({
        text: pasteText,
        assembly_mode: assemblyMode,
        construct_name: backbone.name || 'pasted_construct',
        default_orientation: '+',
      });
      setPreview(previewResponse);
      setRows(previewResponse.rows);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : '导入失败');
    } finally {
      setLoading(false);
    }
  };

  const handlePairedGroupChange = (key: string, value: string) => {
    setPairedGroups((current) => current.map((group) => (group.key === key ? { ...group, value } : group)));
  };

  const handlePairedPreview = () => {
    resetResults();
    setLoading(true);
    try {
      const parsedGroups = pairedGroups.map((group) => parsePairedGroupText(group.key, group.value));
      const previewResponse = buildPairedRows(backbone.name, parsedGroups);
      setPreview(previewResponse);
      setRows(previewResponse.rows);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : '导入失败');
      setPreview(null);
      setRows([]);
    } finally {
      setLoading(false);
    }
  };

  const handleAssemblyModeChange = (nextMode: AssemblyMode) => {
    setAssemblyMode(nextMode);
    setPreview(null);
    setRows([]);
    setDesignResult(null);
    setError('');
  };

  const handleInputModeChange = (nextMode: InputMode) => {
    setInputMode(nextMode);
    setPreview(null);
    setRows([]);
    setDesignResult(null);
    setError('');
  };

  const handleDesign = async () => {
    setError('');
    setLoading(true);
    try {
      const response = await designPrimers(payload);
      setDesignResult(response);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : '设计失败');
    } finally {
      setLoading(false);
    }
  };

  const downloadBlob = (blob: Blob, filename: string) => {
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    link.click();
    URL.revokeObjectURL(url);
  };

  const handleExport = async () => {
    setError('');
    setLoading(true);
    try {
      const blob = await exportPrimers(payload);
      downloadBlob(blob, 'primer_results.xlsx');
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : '导出失败');
    } finally {
      setLoading(false);
    }
  };

  const handleSnapGeneExport = async () => {
    setError('');
    setLoading(true);
    try {
      const blob = await exportPrimersForSnapGene(payload);
      downloadBlob(blob, 'primer_results_snapgene.tsv');
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : '导出失败');
    } finally {
      setLoading(false);
    }
  };

  const modeLabel = assemblyMode === 'separate' ? '模式：每个 insert 单独重组' : '模式：多个 insert 一起拼接';

  return (
    <main style={pageStyle}>
      <header style={heroStyle}>
        <div style={{ display: 'grid', gap: 10 }}>
          <span style={heroBadgeStyle}>Homology Recombination Primer Designer</span>
          <div>
            <h1 style={heroTitleStyle}>同源重组引物设计系统</h1>
            <p style={heroCreditStyle}>by wheart_</p>
            <p style={heroDescriptionStyle}>
              backbone 按线性化载体处理并默认全长保留，支持单 insert 重组、多 insert 拼接和分组配对设计。
            </p>
          </div>
        </div>
        <div style={actionStyle}>
          <button onClick={handleDesign} disabled={loading || rows.length === 0}>
            {loading ? '处理中...' : '生成引物'}
          </button>
          <button onClick={handleExport} disabled={loading || rows.length === 0}>
            导出结果
          </button>
          <button onClick={handleSnapGeneExport} disabled={loading || rows.length === 0}>
            导出 SnapGene
          </button>
        </div>
      </header>

      <section style={heroStatsStyle}>
        <div style={statCardStyle}>
          <span style={statLabelStyle}>输入模式</span>
          <strong>{inputMode === 'upload' ? '上传文件' : inputMode === 'paste' ? '在线粘贴' : '分组配对'}</strong>
        </div>
        <div style={statCardStyle}>
          <span style={statLabelStyle}>组装模式</span>
          <strong>{assemblyMode === 'separate' ? '分别重组' : '一起拼接'}</strong>
        </div>
        <div style={statCardStyle}>
          <span style={statLabelStyle}>当前 insert</span>
          <strong>{rows.length} 条</strong>
        </div>
      </section>

      <BackboneForm
        backbone={backbone}
        settings={settings}
        onBackboneChange={setBackbone}
        onSettingsChange={setSettings}
      />

      <section style={cardStyle}>
        <div style={{ display: 'grid', gap: 12 }}>
          <div style={{ display: 'grid', gap: 8 }}>
            <h2 style={{ margin: 0, fontSize: 20 }}>Insert 输入</h2>
            <p style={{ margin: 0, color: '#475569' }}>
              支持上传 Excel/CSV，或直接在线粘贴。可用 sequence 单列，或 name + sequence 两列；默认按 5′→3′ 方向处理，每行一个 insert。
            </p>
          </div>

          <div style={toggleRowStyle}>
            <div style={toggleGroupStyle}>
              <button type="button" onClick={() => handleInputModeChange('upload')} style={getToggleStyle(inputMode === 'upload')}>
                上传文件
              </button>
              <button type="button" onClick={() => handleInputModeChange('paste')} style={getToggleStyle(inputMode === 'paste')}>
                在线粘贴
              </button>
              <button type="button" onClick={() => handleInputModeChange('paired')} style={getToggleStyle(inputMode === 'paired')}>
                分组配对
              </button>
            </div>
            <div style={toggleGroupStyle}>
              <button
                type="button"
                onClick={() => handleAssemblyModeChange('separate')}
                style={getToggleStyle(assemblyMode === 'separate')}
              >
                分别重组
              </button>
              <button
                type="button"
                onClick={() => handleAssemblyModeChange('combined')}
                style={getToggleStyle(assemblyMode === 'combined')}
              >
                一起拼接
              </button>
            </div>
          </div>

          {inputMode === 'upload' ? (
            <FileUpload
              accept=".csv,.xlsx,.xls"
              label="上传 insert 文件"
              hint="支持 sequence 单列，或 name + sequence 两列；orientation 可选，完整旧模板也继续支持。"
              onFileSelect={handleFileSelect}
            />
          ) : inputMode === 'paste' ? (
            <div style={{ display: 'grid', gap: 12 }}>
              <label style={fieldStyle}>
                <span>在线粘贴 insert</span>
                <textarea
                  rows={8}
                  value={pasteText}
                  onChange={(event) => setPasteText(event.target.value)}
                  placeholder={"支持直接粘贴 Excel 两列内容，例如：\nname\tsequence\ninsert_A\tATGCATGCATGC\ninsert_B\tGGCCGGCCGGCC\n\n也支持仅粘贴序列：\nATGCATGCATGC"}
                />
              </label>
              <div style={{ display: 'flex', gap: 12, alignItems: 'center', flexWrap: 'wrap' }}>
                <span style={{ color: '#475569' }}>默认方向：5′→3′（+）</span>
                <button type="button" onClick={handlePastePreview} disabled={loading || !pasteText.trim()}>
                  {loading ? '处理中...' : '生成预览'}
                </button>
              </div>
            </div>
          ) : (
            <PairedInsertGroupsForm
              groups={pairedGroups}
              loading={loading}
              onGroupChange={handlePairedGroupChange}
              onPreview={handlePairedPreview}
            />
          )}
          {inputMode === 'paired' ? (
            <p style={{ margin: 0, color: '#475569' }}>
              分组配对模式会按列顺序设置 order，例如 A 组为 1、B 组为 2，并生成 {`{backbone}--A1--B1`} 这种 construct 名称。
            </p>
          ) : null}
        </div>
      </section>

      {error ? <div style={errorStyle}>{error}</div> : null}
      {preview ? <InsertBatchTable rows={rows} preview={preview} modeLabel={modeLabel} /> : null}
      {designResult ? (
        <section style={cardStyle}>
          <div style={summaryStyle}>
            <span>构建任务 {designResult.summary.construct_count}</span>
            <span>insert {designResult.summary.insert_count}</span>
            <span>引物 {designResult.summary.primer_count}</span>
          </div>
          {designResult.warnings.length ? (
            <ul style={{ margin: 0, paddingLeft: 20, color: '#b45309' }}>
              {designResult.warnings.map((warning) => (
                <li key={warning}>{warning}</li>
              ))}
            </ul>
          ) : null}
        </section>
      ) : null}
      {designResult ? <ResultTable results={designResult.results} /> : null}
    </main>
  );
}

const pageStyle: CSSProperties = {
  minHeight: '100vh',
  maxWidth: 1400,
  margin: '0 auto',
  padding: '40px 24px 56px',
  display: 'grid',
  gap: 22,
};

const heroStyle: CSSProperties = {
  display: 'flex',
  justifyContent: 'space-between',
  gap: 20,
  alignItems: 'flex-start',
  flexWrap: 'wrap',
  padding: 28,
  borderRadius: 24,
  background: 'linear-gradient(135deg, rgba(255,255,255,0.94) 0%, rgba(239,246,255,0.96) 100%)',
  border: '1px solid rgba(148, 163, 184, 0.18)',
  boxShadow: '0 24px 60px rgba(15, 23, 42, 0.10)',
  backdropFilter: 'blur(10px)',
};

const heroBadgeStyle: CSSProperties = {
  display: 'inline-flex',
  alignItems: 'center',
  width: 'fit-content',
  padding: '6px 12px',
  borderRadius: 999,
  background: '#dbeafe',
  color: '#1d4ed8',
  fontSize: 13,
  fontWeight: 700,
  letterSpacing: '0.04em',
};

const heroTitleStyle: CSSProperties = {
  margin: 0,
  fontSize: 38,
  lineHeight: 1.1,
};

const heroCreditStyle: CSSProperties = {
  margin: '8px 0 0',
  color: '#475569',
  fontSize: 15,
  fontWeight: 600,
};

const heroDescriptionStyle: CSSProperties = {
  margin: '12px 0 0',
  color: '#475569',
  maxWidth: 720,
  lineHeight: 1.7,
};

const heroStatsStyle: CSSProperties = {
  display: 'grid',
  gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
  gap: 14,
};

const statCardStyle: CSSProperties = {
  display: 'grid',
  gap: 6,
  padding: 18,
  borderRadius: 18,
  background: 'rgba(255,255,255,0.9)',
  border: '1px solid rgba(148, 163, 184, 0.16)',
  boxShadow: '0 14px 34px rgba(15, 23, 42, 0.07)',
};

const statLabelStyle: CSSProperties = {
  color: '#64748b',
  fontSize: 13,
};

const actionStyle: CSSProperties = {
  display: 'flex',
  gap: 12,
  flexWrap: 'wrap',
  alignSelf: 'center',
};

const cardStyle: CSSProperties = {
  display: 'grid',
  gap: 16,
  padding: 22,
  background: 'rgba(255,255,255,0.92)',
  borderRadius: 20,
  border: '1px solid rgba(148, 163, 184, 0.14)',
  boxShadow: '0 18px 44px rgba(15, 23, 42, 0.08)',
  backdropFilter: 'blur(8px)',
};

const errorStyle: CSSProperties = {
  padding: 16,
  background: 'linear-gradient(135deg, #fff1f2 0%, #ffe4e6 100%)',
  color: '#b91c1c',
  borderRadius: 16,
  border: '1px solid #fecdd3',
};

const summaryStyle: CSSProperties = {
  display: 'flex',
  gap: 16,
  fontWeight: 600,
  flexWrap: 'wrap',
  color: '#0f172a',
};

const toggleRowStyle: CSSProperties = {
  display: 'flex',
  justifyContent: 'space-between',
  gap: 14,
  flexWrap: 'wrap',
};

const toggleGroupStyle: CSSProperties = {
  display: 'flex',
  gap: 8,
  flexWrap: 'wrap',
};

const fieldStyle: CSSProperties = {
  display: 'grid',
  gap: 8,
};

function getToggleStyle(active: boolean): CSSProperties {
  return {
    padding: '9px 16px',
    borderRadius: 999,
    border: active ? '1px solid #2563eb' : '1px solid #cbd5e1',
    background: active ? 'linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%)' : 'rgba(255,255,255,0.88)',
    color: active ? '#1d4ed8' : '#0f172a',
    cursor: 'pointer',
    boxShadow: active ? 'inset 0 0 0 1px rgba(37, 99, 235, 0.08)' : 'none',
  };
}
