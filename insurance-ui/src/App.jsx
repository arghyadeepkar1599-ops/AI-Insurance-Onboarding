import { useState } from "react";

function App() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);

  const upload = async () => {
    if (!file) {
      alert("Please select a file");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch(
      "http://127.0.0.1:8000/upload",
      {
        method: "POST",
        body: formData
      }
    );

    const data = await response.json();
    setResult(data);
  };

  return (
    <div style={{ padding: "30px" }}>
      <h1>AI Digital Policy Onboarding Platform</h1>

      <input
        type="file"
        onChange={(e) =>
          setFile(e.target.files[0])
        }
      />

      <br />
      <br />

      <button onClick={upload}>
        Upload Application
      </button>

      {result && (
        <div style={{ marginTop: "20px" }}>
          <h2>AI Extracted Data</h2>

          <pre>
            {JSON.stringify(result.data, null, 2)}
          </pre>

          <h2>Risk Classification</h2>

          <h3>{result.risk}</h3>

          <h2>AI Summary</h2>

          <pre>{result.summary}</pre>

          <h2>Validation Issues</h2>

          <pre>
            {JSON.stringify(
              result.issues,
              null,
              2
            )}
          </pre>
        </div>
      )}
    </div>
  );
}

export default App;