
import React, { useEffect, useState } from 'react';

const STAGES = [
    { id: 'ingress', label: 'Ingress', icon: '📥' },
    { id: 'validation', label: 'Validation', icon: '✅' },
    { id: 'auth', label: 'Auth', icon: '🛡️' },
    { id: 'resolution', label: 'Resolution', icon: '🧩' },
    { id: 'policy', label: 'Policy', icon: '⚖️' },
    { id: 'audit', label: 'Audit', icon: '📝' },
    { id: 'execution', label: 'Execution', icon: '🚀' },
];

const SecurityPipeline = () => {
    const [activeStage, setActiveStage] = useState(null);
    const [logs, setLogs] = useState([]);
    const [status, setStatus] = useState('idle'); // idle, active, success, error

    useEffect(() => {
        const eventSource = new EventSource('http://localhost:8000/events');

        eventSource.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                // data = { stage: "ingress", status: "active", details: "..." }

                console.log("Event:", data);

                if (data.status === 'active') {
                    setActiveStage(data.stage);
                    setStatus('active');
                } else if (data.status === 'success') {
                    setStatus('success');
                } else if (data.status === 'error') {
                    setStatus('error');
                }

                setLogs(prev => [...prev.slice(-4), data]); // Keep last 5 logs
            } catch (e) {
                console.error("Parse error", e);
            }
        };

        return () => {
            eventSource.close();
        };
    }, []);

    return (
        <div className="w-full max-w-4xl mx-auto mt-12 bg-slate-800/50 rounded-2xl p-8 backdrop-blur-sm border border-slate-700/50">
            <div className="flex justify-between items-center mb-6">
                <h2 className="text-xl font-semibold text-slate-300">Security Pipeline</h2>
                <div className="flex items-center gap-2">
                    <span className={`h-2 w-2 rounded-full ${status === 'active' ? 'bg-green-400 animate-pulse' : 'bg-slate-600'}`}></span>
                    <span className="text-xs text-slate-500 uppercase tracking-wider">{status}</span>
                </div>
            </div>

            {/* Pipeline Visualization */}
            <div className="flex justify-between items-center relative">
                {/* Connecting Line */}
                <div className="absolute top-1/2 left-0 w-full h-1 bg-slate-700 -z-10 rounded-full"></div>

                {STAGES.map((stage, index) => {
                    const isActive = activeStage === stage.id;
                    const isPast = activeStage && STAGES.findIndex(s => s.id === activeStage) > index;

                    return (
                        <div key={stage.id} className="flex flex-col items-center gap-3 relative group">
                            <div
                                className={`
                  w-14 h-14 rounded-full flex items-center justify-center text-xl transition-all duration-500 z-10
                  ${isActive ? 'bg-blue-500 scale-110 shadow-lg shadow-blue-500/50 ring-4 ring-blue-500/20' :
                                        isPast ? 'bg-green-500 text-slate-900' : 'bg-slate-800 border-2 border-slate-600 text-slate-600'}
                `}
                            >
                                {stage.icon}
                            </div>
                            <span className={`text-sm font-medium transition-colors ${isActive ? 'text-blue-400' : isPast ? 'text-green-400' : 'text-slate-600'}`}>
                                {stage.label}
                            </span>

                            {/* Tooltip for logs */}
                            {isActive && logs.length > 0 && (
                                <div className="absolute top-20 left-1/2 -translate-x-1/2 w-48 bg-slate-900 border border-slate-700 p-3 rounded-lg shadow-xl text-xs text-slate-300 z-20">
                                    <p className="font-bold text-blue-400 mb-1">{logs[logs.length - 1].status.toUpperCase()}</p>
                                    <p>{logs[logs.length - 1].details}</p>
                                </div>
                            )}
                        </div>
                    );
                })}
            </div>
        </div>
    );
};

export default SecurityPipeline;
