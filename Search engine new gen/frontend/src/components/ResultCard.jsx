
import React from 'react';

const ResultCard = ({ result, onOpen }) => {
    // result = { file: "path/to/file.py", line: 10, content: "def foo():" }

    return (
        <div
            onClick={() => onOpen(result.file)}
            className="group relative bg-slate-800/50 hover:bg-slate-700/50 border border-slate-700 hover:border-blue-500/50 rounded-xl p-4 transition-all duration-300 backdrop-blur-sm cursor-pointer overflow-hidden transform hover:scale-[1.01]"
        >
            {/* Glow Effect */}
            <div className="absolute inset-0 bg-blue-500/5 opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none"></div>

            <div className="flex items-start justify-between mb-2">
                <div className="flex items-center gap-2 overflow-hidden">
                    <span className="text-2xl transition-transform group-hover:scale-110 duration-300">📄</span>
                    <span className="text-sm font-semibold text-blue-300 truncate font-mono group-hover:text-blue-200 transition-colors">
                        {result.display_path || result.file}
                    </span>
                </div>
                <div className="flex items-center gap-3">
                    <span className="opacity-0 group-hover:opacity-100 text-xs text-blue-400 font-medium transition-opacity duration-300">OPEN ↗</span>
                    <span className="text-xs font-mono text-slate-500 bg-slate-900/50 px-2 py-1 rounded">
                        Ln {result.line}
                    </span>
                </div>
            </div>

            <div className="bg-slate-950/50 rounded-lg p-3 font-mono text-xs text-slate-300 overflow-x-auto border border-slate-800 group-hover:border-slate-700 transition-colors">
                <code>{result.content}</code>
            </div>
        </div>
    );
};

export default ResultCard;
