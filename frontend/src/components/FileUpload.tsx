import type { ChangeEvent } from 'react';

type FileUploadProps = {
  accept?: string;
  label: string;
  hint?: string;
  onFileSelect: (file: File) => void;
};

export function FileUpload({ accept, label, hint, onFileSelect }: FileUploadProps) {
  const handleChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      onFileSelect(file);
    }
  };

  return (
    <label
      style={{
        display: 'grid',
        gap: 10,
        padding: 16,
        borderRadius: 16,
        background: '#f8fafc',
        border: '1px dashed #93c5fd',
      }}
    >
      <span style={{ fontWeight: 700 }}>{label}</span>
      {hint ? <span style={{ color: '#475569', fontSize: 14, lineHeight: 1.6 }}>{hint}</span> : null}
      <input type="file" accept={accept} onChange={handleChange} />
    </label>
  );
}
