import React from 'react';
import { 
  FolderGit2, 
  FileText, 
  Table, 
  Presentation, 
  Download, 
  RefreshCw, 
  ExternalLink,
  HardDrive
} from 'lucide-react';
import { OutputFile } from '../types';

interface FileExplorerViewProps {
  files: OutputFile[];
  onRefresh: () => void;
}

export const FileExplorerView: React.FC<FileExplorerViewProps> = ({
  files,
  onRefresh
}) => {
  const getFileIcon = (ext: string) => {
    switch (ext) {
      case '.docx':
      case '.doc':
        return <FileText className="w-5 h-5 text-sky-400" />;
      case '.xlsx':
      case '.xls':
      case '.csv':
        return <Table className="w-5 h-5 text-emerald-400" />;
      case '.pptx':
      case '.ppt':
        return <Presentation className="w-5 h-5 text-amber-400" />;
      default:
        return <FileText className="w-5 h-5 text-slate-400" />;
    }
  };

  const formatBytes = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return `${parseFloat((bytes / Math.pow(k, i)).toFixed(1))} ${sizes[i]}`;
  };

  return (
    <div className="space-y-4 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-base font-bold text-slate-100 flex items-center space-x-2">
            <FolderGit2 className="w-5 h-5 text-teal-400" />
            <span>Generated Deliverables & Desktop Artifacts</span>
          </h2>
          <p className="text-xs text-slate-400">
            Real files generated on local disk by Document and Desktop Agents in <code className="text-teal-300 font-mono text-[11px]">output/</code>.
          </p>
        </div>

        <button
          onClick={onRefresh}
          className="flex items-center space-x-1.5 px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white border border-slate-700 text-xs transition-all"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Refresh Files</span>
        </button>
      </div>

      {files.length === 0 ? (
        <div className="glass-panel rounded-2xl p-12 text-center space-y-3 border border-slate-800">
          <HardDrive className="w-10 h-10 text-slate-500 mx-auto" />
          <h3 className="text-sm font-semibold text-slate-300">No Generated Files Found</h3>
          <p className="text-xs text-slate-500 max-w-sm mx-auto">
            Execute a productivity goal or run a demo scenario to generate Word documents, Excel spreadsheets, and PowerPoint slide decks.
          </p>
        </div>
      ) : (
        <div className="glass-panel rounded-2xl border border-slate-800 overflow-hidden shadow-lg">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#060D17] text-slate-400 font-semibold border-b border-slate-800">
                <tr>
                  <th className="p-3.5 pl-4">Artifact Name</th>
                  <th className="p-3.5">Relative Path</th>
                  <th className="p-3.5">File Size</th>
                  <th className="p-3.5">Modified At</th>
                  <th className="p-3.5 text-right pr-4">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-mono">
                {files.map((f, idx) => (
                  <tr key={idx} className="hover:bg-slate-800/40 transition-colors">
                    <td className="p-3.5 pl-4 flex items-center space-x-2.5 font-sans font-medium text-slate-200">
                      {getFileIcon(f.extension)}
                      <span className="truncate max-w-[200px]">{f.filename}</span>
                    </td>
                    <td className="p-3.5 text-slate-400 text-[11px]">
                      {f.relative_path}
                    </td>
                    <td className="p-3.5 text-slate-300">
                      {formatBytes(f.size_bytes)}
                    </td>
                    <td className="p-3.5 text-slate-400 text-[11px]">
                      {f.modified_at.split('T')[0]} {f.modified_at.split('T')[1]?.slice(0, 5)}
                    </td>
                    <td className="p-3.5 text-right pr-4 font-sans">
                      <a
                        href={`/api/download/${encodeURIComponent(f.relative_path)}`}
                        download
                        className="inline-flex items-center space-x-1 px-3 py-1.5 rounded-lg bg-teal-600/20 hover:bg-teal-600 text-teal-300 hover:text-white border border-teal-500/40 text-[11px] font-semibold transition-all"
                      >
                        <Download className="w-3 h-3" />
                        <span>Download</span>
                      </a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
