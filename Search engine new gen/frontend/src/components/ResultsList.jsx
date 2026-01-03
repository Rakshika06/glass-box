
import React from 'react';
import ResultCard from './ResultCard';

const ResultsList = ({ results, isLoading, query, onResultClick }) => {
    if (isLoading) {
        return (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 animate-pulse">
                {[1, 2, 3, 4].map((i) => (
                    <div key={i} className="h-32 bg-slate-800/30 rounded-xl border border-slate-800/50"></div>
                ))}
            </div>
        );
    }

    if (!results || results.length === 0) {
        if (query) {
            return (
                <div className="text-center text-slate-500 mt-10">
                    <p>No results found for "{query}"</p>
                    <p className="text-xs opacity-50 mt-1">Try broadening your search.</p>
                </div>
            );
        }
        return null;
    }

    return (
        <div className="mt-8">
            <h3 className="text-lg font-medium text-slate-300 mb-4 px-1">
                Found <span className="text-blue-400">{results.length}</span> matches
            </h3>
            <div className="grid grid-cols-1 gap-4">
                {results.map((res, index) => (
                    <ResultCard key={index} result={res} onOpen={onResultClick} />
                ))}
            </div>
        </div>
    );
};

export default ResultsList;
