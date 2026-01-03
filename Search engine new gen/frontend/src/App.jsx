
import React, { useState } from 'react';
import SearchBar from './components/SearchBar';
import SecurityPipeline from './components/SecurityPipeline';
import ResultsList from './components/ResultsList';

function App() {
  const [results, setResults] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [lastQuery, setLastQuery] = useState("");

  const handleSearch = async (query) => {
    console.log("Searching for:", query);
    setIsLoading(true);
    setLastQuery(query);
    setResults([]); // Clear previous

    // Construct MCP Request Payload
    const payload = {
      jsonrpc: "2.0",
      intent: "search",
      params: {
        arguments: {
          query: query
        }
      },
      id: Date.now()
    };

    try {
      const resp = await fetch('http://localhost:8000/mcp', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          source: "frontend",
          payload: payload
        }),
      });

      const data = await resp.json();
      console.log("Response:", data);

      // Parse MCP Response
      // Expected: { jsonrpc, result: [...matches], id }
      // Or if LLM returned tool call, the Execution Handler returns the result of the tool
      // The tool `grep_search` returns a list of dicts.
      // So `data.result` should be that list.

      if (data.result) {
        setResults(data.result);
      } else if (data.error) {
        console.error("MCP Error:", data.error);
      }

    } catch (error) {
      console.error("Search failed:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleOpenFile = async (filePath) => {
    // Construct Request for open_file
    const payload = {
      jsonrpc: "2.0",
      intent: "execute", // Direct execution, no AI needed
      method: "tools/call",
      params: {
        name: "open_file",
        arguments: {
          path: filePath
        }
      },
      id: Date.now()
    };

    try {
      await fetch('http://localhost:8000/mcp', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ source: "frontend", payload: payload }),
      });
      // We don't really need to wait for response unless we want to show success message
    } catch (e) {
      console.error("Open file failed", e);
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 py-10 px-4 text-white">
      <SearchBar onSearch={handleSearch} />

      <div className="max-w-4xl mx-auto mt-8 flex flex-col gap-10">
        <SecurityPipeline />

        <ResultsList results={results} isLoading={isLoading} query={lastQuery} onResultClick={handleOpenFile} />
      </div>
    </div>
  );
}

export default App;
