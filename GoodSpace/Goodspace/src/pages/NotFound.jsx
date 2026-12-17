import React from 'react';
import { Link } from 'react-router-dom';
import { Compass } from 'lucide-react';
import EmptyState from '../components/EmptyState';

export default function NotFound() {
  return (
    <div className="page-wrapper container" style={{ maxWidth: 640 }}>
      <EmptyState
        icon={Compass}
        title="Page not found"
        description="The page you are looking for does not exist or has been relocated."
        actionLabel="Back to Home"
        actionLink="/"
      />
    </div>
  );
}
