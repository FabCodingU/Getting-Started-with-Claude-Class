'use client';

import React, { useState, useMemo, useEffect } from 'react';
import { Expense, ExpenseCategory } from '@/types';
import { formatCurrency, categoryIcons } from '@/lib/utils';
import { isWithinInterval, parseISO } from 'date-fns';
import Modal from './Modal';
import Button from './Button';

interface ExportModalProps {
  isOpen: boolean;
  onClose: () => void;
  expenses: Expense[];
  onExport: (filteredExpenses: Expense[]) => void;
}

const allCategories: ExpenseCategory[] = [
  'Food',
  'Transportation',
  'Entertainment',
  'Shopping',
  'Bills',
  'Housing',
  'Other',
];

export default function ExportModal({ isOpen, onClose, expenses, onExport }: ExportModalProps) {
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [selectedCategories, setSelectedCategories] = useState<Set<ExpenseCategory>>(
    new Set(allCategories)
  );

  // Reset filters when modal opens
  useEffect(() => {
    if (isOpen) {
      setStartDate('');
      setEndDate('');
      setSelectedCategories(new Set(allCategories));
    }
  }, [isOpen]);

  // Calculate filtered expenses
  const filteredExpenses = useMemo(() => {
    return expenses.filter(expense => {
      // Category filter
      if (!selectedCategories.has(expense.category)) {
        return false;
      }

      // Date range filter
      if (startDate && endDate) {
        try {
          const expenseDate = parseISO(expense.date);
          const start = parseISO(startDate);
          const end = parseISO(endDate);
          if (!isWithinInterval(expenseDate, { start, end })) {
            return false;
          }
        } catch {
          return false;
        }
      } else if (startDate) {
        // Only start date provided
        try {
          const expenseDate = parseISO(expense.date);
          const start = parseISO(startDate);
          if (expenseDate < start) {
            return false;
          }
        } catch {
          return false;
        }
      } else if (endDate) {
        // Only end date provided
        try {
          const expenseDate = parseISO(expense.date);
          const end = parseISO(endDate);
          if (expenseDate > end) {
            return false;
          }
        } catch {
          return false;
        }
      }

      return true;
    });
  }, [expenses, selectedCategories, startDate, endDate]);

  const handleCategoryToggle = (category: ExpenseCategory) => {
    setSelectedCategories(prev => {
      const newSet = new Set(prev);
      if (newSet.has(category)) {
        newSet.delete(category);
      } else {
        newSet.add(category);
      }
      return newSet;
    });
  };

  const handleSelectAll = () => {
    setSelectedCategories(new Set(allCategories));
  };

  const handleDeselectAll = () => {
    setSelectedCategories(new Set());
  };

  const handleExport = () => {
    if (filteredExpenses.length === 0) {
      alert('No expenses match the selected filters');
      return;
    }
    onExport(filteredExpenses);
    onClose();
  };

  const totalAmount = filteredExpenses.reduce((sum, exp) => sum + exp.amount, 0);

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Export Expenses to CSV">
      <div className="space-y-6">
        {/* Date Range Filters */}
        <div>
          <h4 className="text-sm font-semibold text-gray-900 mb-3">Date Range</h4>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-gray-600 mb-1">From Date</label>
              <input
                type="date"
                className="input w-full"
                value={startDate}
                onChange={e => setStartDate(e.target.value)}
              />
            </div>
            <div>
              <label className="block text-xs text-gray-600 mb-1">To Date</label>
              <input
                type="date"
                className="input w-full"
                value={endDate}
                onChange={e => setEndDate(e.target.value)}
              />
            </div>
          </div>
          {startDate || endDate ? (
            <button
              onClick={() => {
                setStartDate('');
                setEndDate('');
              }}
              className="text-xs text-primary-600 hover:text-primary-700 mt-2"
            >
              Clear dates
            </button>
          ) : null}
        </div>

        {/* Category Selection */}
        <div>
          <div className="flex items-center justify-between mb-3">
            <h4 className="text-sm font-semibold text-gray-900">Categories</h4>
            <div className="flex gap-2">
              <button
                onClick={handleSelectAll}
                className="text-xs text-primary-600 hover:text-primary-700"
              >
                Select All
              </button>
              <span className="text-xs text-gray-400">|</span>
              <button
                onClick={handleDeselectAll}
                className="text-xs text-primary-600 hover:text-primary-700"
              >
                Deselect All
              </button>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            {allCategories.map(category => {
              const categoryExpenses = expenses.filter(e => e.category === category);
              const isSelected = selectedCategories.has(category);

              return (
                <label
                  key={category}
                  className={`flex items-center gap-2 p-3 border-2 rounded-lg cursor-pointer transition-all ${
                    isSelected
                      ? 'border-primary-500 bg-primary-50'
                      : 'border-gray-200 bg-white hover:border-gray-300'
                  } ${categoryExpenses.length === 0 ? 'opacity-50' : ''}`}
                >
                  <input
                    type="checkbox"
                    checked={isSelected}
                    onChange={() => handleCategoryToggle(category)}
                    disabled={categoryExpenses.length === 0}
                    className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
                  />
                  <span className="text-lg">{categoryIcons[category]}</span>
                  <div className="flex-1 min-w-0">
                    <div className="text-sm font-medium text-gray-900">{category}</div>
                    <div className="text-xs text-gray-500">
                      {categoryExpenses.length} expense{categoryExpenses.length !== 1 ? 's' : ''}
                    </div>
                  </div>
                </label>
              );
            })}
          </div>
        </div>

        {/* Export Preview */}
        <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
          <h4 className="text-sm font-semibold text-gray-900 mb-2">Export Preview</h4>
          <div className="space-y-2">
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-600">Expenses to export:</span>
              <span className="text-sm font-semibold text-gray-900">
                {filteredExpenses.length} of {expenses.length}
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-600">Total amount:</span>
              <span className="text-sm font-semibold text-gray-900">
                {formatCurrency(totalAmount)}
              </span>
            </div>
            {selectedCategories.size < allCategories.length && (
              <div className="flex justify-between items-center pt-2 border-t border-gray-200">
                <span className="text-xs text-gray-500">Selected categories:</span>
                <span className="text-xs text-gray-700">
                  {selectedCategories.size} of {allCategories.length}
                </span>
              </div>
            )}
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex gap-3 pt-2">
          <Button variant="secondary" onClick={onClose} className="flex-1">
            Cancel
          </Button>
          <Button
            variant="primary"
            onClick={handleExport}
            disabled={filteredExpenses.length === 0}
            className="flex-1"
          >
            Export CSV ({filteredExpenses.length})
          </Button>
        </div>
      </div>
    </Modal>
  );
}
