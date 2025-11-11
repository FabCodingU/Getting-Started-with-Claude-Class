'use client';

import React, { useState } from 'react';
import { useExpenses } from '@/lib/ExpenseContext';
import { Expense } from '@/types';
import { exportToCSV } from '@/lib/utils';
import Dashboard from '@/components/Dashboard';
import ExpenseList from '@/components/ExpenseList';
import ExpenseChart from '@/components/ExpenseChart';
import ExpenseForm from '@/components/ExpenseForm';
import Modal from '@/components/Modal';
import Button from '@/components/Button';
import ExportModal from '@/components/ExportModal';

export default function Home() {
  const { expenses, addExpense, updateExpense, deleteExpense, isLoading } = useExpenses();
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingExpense, setEditingExpense] = useState<Expense | null>(null);
  const [activeTab, setActiveTab] = useState<'dashboard' | 'expenses'>('dashboard');
  const [isExportModalOpen, setIsExportModalOpen] = useState(false);

  const handleAddExpense = () => {
    setEditingExpense(null);
    setIsModalOpen(true);
  };

  const handleEditExpense = (expense: Expense) => {
    setEditingExpense(expense);
    setIsModalOpen(true);
  };

  const handleFormSubmit = (formData: any) => {
    if (editingExpense) {
      updateExpense(editingExpense.id, formData);
    } else {
      addExpense(formData);
    }
    setIsModalOpen(false);
    setEditingExpense(null);
  };

  const handleCloseModal = () => {
    setIsModalOpen(false);
    setEditingExpense(null);
  };

  const handleExportCSV = () => {
    if (expenses.length === 0) {
      alert('No expenses to export');
      return;
    }
    setIsExportModalOpen(true);
  };

  const handleExport = (filteredExpenses: Expense[]) => {
    exportToCSV(filteredExpenses);
  };

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading expenses...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">💰 Expense Tracker</h1>
              <p className="text-sm text-gray-500 mt-1">Manage your personal finances</p>
            </div>
            <div className="flex gap-3">
              <Button variant="secondary" onClick={handleExportCSV}>
                📊 Export CSV
              </Button>
              <Button variant="primary" onClick={handleAddExpense}>
                ➕ Add Expense
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex gap-8">
            <button
              onClick={() => setActiveTab('dashboard')}
              className={`py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                activeTab === 'dashboard'
                  ? 'border-primary-600 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Dashboard
            </button>
            <button
              onClick={() => setActiveTab('expenses')}
              className={`py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                activeTab === 'expenses'
                  ? 'border-primary-600 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              All Expenses
            </button>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'dashboard' ? (
          <div className="space-y-8">
            <Dashboard expenses={expenses} />
            <ExpenseChart expenses={expenses} />
          </div>
        ) : (
          <ExpenseList
            expenses={expenses}
            onEdit={handleEditExpense}
            onDelete={deleteExpense}
          />
        )}

        {expenses.length === 0 && (
          <div className="text-center py-16">
            <div className="text-6xl mb-4">📝</div>
            <h2 className="text-2xl font-semibold text-gray-900 mb-2">No expenses yet</h2>
            <p className="text-gray-600 mb-6">Start tracking your spending by adding your first expense</p>
            <Button variant="primary" onClick={handleAddExpense}>
              Add Your First Expense
            </Button>
          </div>
        )}
      </main>

      {/* Add/Edit Expense Modal */}
      <Modal
        isOpen={isModalOpen}
        onClose={handleCloseModal}
        title={editingExpense ? 'Edit Expense' : 'Add New Expense'}
      >
        <ExpenseForm
          onSubmit={handleFormSubmit}
          onCancel={handleCloseModal}
          initialData={editingExpense || undefined}
        />
      </Modal>

      {/* Export Modal */}
      <ExportModal
        isOpen={isExportModalOpen}
        onClose={() => setIsExportModalOpen(false)}
        expenses={expenses}
        onExport={handleExport}
      />

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <p className="text-center text-sm text-gray-500">
            Expense Tracker © 2024 - Built with Next.js 14, TypeScript & Tailwind CSS
          </p>
        </div>
      </footer>
    </div>
  );
}
