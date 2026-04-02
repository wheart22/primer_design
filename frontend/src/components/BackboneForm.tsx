import type { CSSProperties } from 'react';
import type { BackboneInput, PrimerSettings } from '../types/primer';

type BackboneFormProps = {
  backbone: BackboneInput;
  settings: PrimerSettings;
  onBackboneChange: (next: BackboneInput) => void;
  onSettingsChange: (next: PrimerSettings) => void;
};

export function BackboneForm({ backbone, settings, onBackboneChange, onSettingsChange }: BackboneFormProps) {
  const updateBackbone = <K extends keyof BackboneInput>(key: K, value: BackboneInput[K]) => {
    onBackboneChange({ ...backbone, [key]: value });
  };

  const updateSettings = <K extends keyof PrimerSettings>(key: K, value: PrimerSettings[K]) => {
    onSettingsChange({ ...settings, [key]: value });
  };

  return (
    <section style={sectionStyle}>
      <h2 style={titleStyle}>Backbone 参数</h2>
      <div style={gridStyle}>
        <label style={fieldStyle}>
          <span>名称</span>
          <input value={backbone.name} onChange={(event) => updateBackbone('name', event.target.value)} />
        </label>
        <label style={fieldStyle}>
          <span>同源臂长度</span>
          <input
            type="number"
            value={settings.homology_length}
            onChange={(event) => updateSettings('homology_length', Number(event.target.value))}
          />
        </label>
      </div>
      <label style={fieldStyle}>
        <span>Backbone 序列</span>
        <textarea
          rows={8}
          value={backbone.sequence}
          onChange={(event) => updateBackbone('sequence', event.target.value)}
          placeholder="粘贴线性化 backbone 全序列"
        />
      </label>
      <p style={{ margin: 0, color: '#475569' }}>当前按线性化载体处理，backbone 全长保留。</p>
      <div style={gridStyle}>
        <label style={fieldStyle}>
          <span>Insert 最小退火长度</span>
          <input
            type="number"
            value={settings.insert_min_anneal_length}
            onChange={(event) => updateSettings('insert_min_anneal_length', Number(event.target.value))}
          />
        </label>
        <label style={fieldStyle}>
          <span>Backbone 最小退火长度</span>
          <input
            type="number"
            value={settings.backbone_min_anneal_length}
            onChange={(event) => updateSettings('backbone_min_anneal_length', Number(event.target.value))}
          />
        </label>
        <label style={fieldStyle}>
          <span>Tm 最小值</span>
          <input
            type="number"
            value={settings.target_tm_min}
            onChange={(event) => updateSettings('target_tm_min', Number(event.target.value))}
          />
        </label>
        <label style={fieldStyle}>
          <span>Tm 最大值</span>
          <input
            type="number"
            value={settings.target_tm_max}
            onChange={(event) => updateSettings('target_tm_max', Number(event.target.value))}
          />
        </label>
        <label style={fieldStyle}>
          <span>最小 GC%</span>
          <input
            type="number"
            value={settings.min_gc_percent}
            onChange={(event) => updateSettings('min_gc_percent', Number(event.target.value))}
          />
        </label>
        <label style={fieldStyle}>
          <span>最大 GC%</span>
          <input
            type="number"
            value={settings.max_gc_percent}
            onChange={(event) => updateSettings('max_gc_percent', Number(event.target.value))}
          />
        </label>
      </div>
    </section>
  );
}

const sectionStyle: CSSProperties = {
  display: 'grid',
  gap: 18,
  padding: 22,
  background: 'rgba(255,255,255,0.92)',
  borderRadius: 20,
  border: '1px solid rgba(148, 163, 184, 0.14)',
  boxShadow: '0 18px 44px rgba(15, 23, 42, 0.08)',
};

const titleStyle: CSSProperties = {
  margin: 0,
  fontSize: 22,
};

const gridStyle: CSSProperties = {
  display: 'grid',
  gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
  gap: 14,
};

const fieldStyle: CSSProperties = {
  display: 'grid',
  gap: 8,
  color: '#334155',
};
