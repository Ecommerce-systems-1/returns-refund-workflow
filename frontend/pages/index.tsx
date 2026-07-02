import React from 'react';
export default function Home() {
  return (
    <div className="min-h-screen bg-gray-950 text-gray-100 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-4">Returns & Refund Workflow</h1>
        <p className="text-gray-400 mb-8">Return requests, inspection, approval, and refund processing</p>
        <div className="bg-gray-900 rounded-xl p-6">
          <h2 className="text-xl font-semibold mb-4">API Endpoints</h2>
          <ul className="space-y-2 text-gray-300"><li>/returns</li>
<li>/returns/{id}</li>
<li>/returns/{id}/approve</li>
<li>/returns/{id}/reject</li></ul>
        </div>
      </div>
    </div>
  );
}
