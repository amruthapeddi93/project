
import React, { useEffect, useState } from 'react';
import { analyzeFundamental } from './services/fundamentalService';
import './FundamentalAnalysis.css';

function formatLabel(value) {
  return String(value)
    .replace(/_/g, ' ')
    .replace(/\b\w/g, char => char.toUpperCase());
}

function ValueView({ value }) {
  if (value === null || value === undefined) {
    return <span>Not available</span>;
  }

  if (typeof value === 'boolean') {
    return <span>{value ? 'Yes' : 'No'}</span>;
  }

  if (typeof value !== 'object') {
    return <span>{String(value)}</span>;
  }

  if (Array.isArray(value)) {
    if (value.length === 0) return <span>No data available</span>;

    return (
      <div className="fundamental-array">
        {value.map((item, index) => (
          <div className="fundamental-array-item" key={index}>
            <ValueView value={item} />
          </div>
        ))}
      </div>
    );
  }

  return (
    <div className="fundamental-object">
      {Object.entries(value).map(([key, item]) => (
        <div className="fundamental-data-row" key={key}>
          <strong>{formatLabel(key)}</strong>
          <div><ValueView value={item} /></div>
        </div>
      ))}
    </div>
  );
}

function DataSection({ title, data }) {
  if (
    data === null ||
    data === undefined ||
    (Array.isArray(data) && data.length === 0)
  ) {
    return null;
  }

  return (
    <section className="fundamental-section">
      <h3>{title}</h3>
      <ValueView value={data} />
    </section>
  );
}

function FundamentalAnalysis({ company, onBack }) {
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;

    const fetchAnalysis = async () => {
      setLoading(true);
      setError('');
      setAnalysis(null);

      try {
        const result = await analyzeFundamental(company);

        if (!cancelled) {
          setAnalysis(result.analysis);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message || 'Fundamental analysis failed.');
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    fetchAnalysis();

    return () => {
      cancelled = true;
    };
  }, [company?.yahooTicker]);

  return (
    <div className="fundamental-analysis-container">

      <header className="fundamental-header">
        <button onClick={onBack} className="fundamental-back-button">
          ← Back to Company Details
        </button>

        <div>
          <h2>Fundamental Analysis</h2>
          <p>
            {company?.name} ({company?.yahooTicker})
          </p>
        </div>
      </header>

      {loading && (
        <div className="fundamental-loading">
          Loading fundamental analysis...
        </div>
      )}

      {error && (
        <div className="fundamental-error">
          <h3>Analysis Failed</h3>
          <p>{error}</p>
          <button onClick={() => window.location.reload()}>
            Reload Page
          </button>
        </div>
      )}

      {!loading && !error && analysis && (
        <div className="fundamental-results">

          <DataSection
            title="Financial Metrics"
            data={analysis.metrics}
          />

          <DataSection
            title="Historical Analysis"
            data={analysis.history}
          />

          <DataSection
            title="Peer Comparison"
            data={analysis.peers}
          />

          <DataSection
            title="Data Issues"
            data={analysis.data_issues}
          />

          <DataSection
            title="Fundamental Analysis Report"
            data={analysis.report}
          />

        </div>
      )}

    </div>
  );
}

export default FundamentalAnalysis;
