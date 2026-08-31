// src/components/ErrorAlert.jsx
import React from 'react';

export default function ErrorAlert({ status, message }) {
  let title = 'System Error';
  if (status === 422) title = 'Validation Error (422)';
  else if (status === 503) title = 'Risk Service Unavailable (503)';
  else if (status === 500) title = 'Engine Internal Error (500)';

  return (
    <div className="mt-4 p-4 border-l-4 border-rose-500 bg-rose-950/60 rounded-r-lg shadow">
      <p className="font-bold text-rose-300 text-sm flex items-center gap-1.5">
        <span className="w-2 h-2 rounded-full bg-rose-400"></span>
        {title}
      </p>
      <p className="text-rose-200 text-sm mt-1">{message}</p>
    </div>
  );
}

