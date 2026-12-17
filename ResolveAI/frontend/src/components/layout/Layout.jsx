import React, { useState } from 'react';
import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';
import Topbar from './Topbar';
import NewComplaintModal from '../complaints/NewComplaintModal';

export default function Layout() {
  const [newComplaintModalOpen, setNewComplaintModalOpen] = useState(false);

  return (
    <div className="min-h-screen bg-bg-primary flex">
      {/* Persistent Left Sidebar */}
      <Sidebar />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0 lg:pl-72 transition-all duration-300">
        {/* Sticky Topbar */}
        <Topbar onOpenNewComplaint={() => setNewComplaintModalOpen(true)} />

        {/* Dynamic Route View */}
        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </div>

      {/* Global Quick Action Modal */}
      <NewComplaintModal
        isOpen={newComplaintModalOpen}
        onClose={() => setNewComplaintModalOpen(false)}
      />
    </div>
  );
}
