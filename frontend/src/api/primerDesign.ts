import type {
  AssemblyMode,
  ImportPreviewResponse,
  PastePreviewRequest,
  PrimerDesignRequest,
  PrimerDesignResponse,
} from '../types/primer';

const API_BASE = 'http://127.0.0.1:8000/api';

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const data = await response.json().catch(() => ({ detail: '请求失败' }));
    throw new Error(data.detail ?? '请求失败');
  }
  return response.json() as Promise<T>;
}

export async function previewImport(file: File, assemblyMode: AssemblyMode): Promise<ImportPreviewResponse> {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('assembly_mode', assemblyMode);

  const response = await fetch(`${API_BASE}/import-preview`, {
    method: 'POST',
    body: formData,
  });

  return handleResponse<ImportPreviewResponse>(response);
}

export async function previewPaste(payload: PastePreviewRequest): Promise<ImportPreviewResponse> {
  const response = await fetch(`${API_BASE}/paste-preview`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  });

  return handleResponse<ImportPreviewResponse>(response);
}

export async function designPrimers(payload: PrimerDesignRequest): Promise<PrimerDesignResponse> {
  const response = await fetch(`${API_BASE}/design`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  });

  return handleResponse<PrimerDesignResponse>(response);
}

export async function exportPrimers(payload: PrimerDesignRequest): Promise<Blob> {
  const response = await fetch(`${API_BASE}/export`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const data = await response.json().catch(() => ({ detail: '导出失败' }));
    throw new Error(data.detail ?? '导出失败');
  }

  return response.blob();
}

export async function exportPrimersForSnapGene(payload: PrimerDesignRequest): Promise<Blob> {
  const response = await fetch(`${API_BASE}/export-snapgene`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const data = await response.json().catch(() => ({ detail: '导出失败' }));
    throw new Error(data.detail ?? '导出失败');
  }

  return response.blob();
}
