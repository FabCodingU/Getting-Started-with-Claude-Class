'use client';

import React, { useState, useMemo } from 'react';
import { Expense, ExpenseCategory, ExpenseFilters } from '@/types';
import { formatCurrency, formatDate, categoryIcons } from '@/lib/utils';
import { isWithinInterval, parseISO } from 'date-fns';
import Button from './Button';
import Card from './Card';

interface ExpenseListProps {
  expenses: Expense[];
  onEdit: (expense: Expense) => void;
  onDelete: (id: string) => void;
}

const categories: Array<{ value: ExpenseCategory | 'All'; label: string }> = [
  { value: 'All', label: 'All Categories' },
  { value: 'Food', label: '🍔 Food' },
  { value: 'Transportation', label: '🚗 Transportation' },
  { value: 'Entertainment', label: '🎬 Entertainment' },
  { value: 'Shopping', label: '🛍️ Shopping' },
  { value: 'Bills', label: '📄 Bills' },
  { value: 'Housing', label: '🏠 Housing' },
  { value: 'Other', label: '📦 Other' },
];

export default function ExpenseList({ expenses, onEdit, onDelete }: ExpenseListProps) {
  const [filters, setFilters] = useState<ExpenseFilters>({
    category: 'All',
    searchQuery: '',
  });

  const [deleteConfirm, setDeleteConfirm] = useState<string | null>(null);

  const filteredExpenses = useMemo(() => {
    return expenses.filter(expense => {
      // Category filter
      if (filters.category && filters.category !== 'All' && expense.category !== filters.category) {
        return false;
      }

      // Date range filter
      if (filters.startDate && filters.endDate) {
        try {
          const expenseDate = parseISO(expense.date);
          const start = parseISO(filters.startDate);
          const end = parseISO(filters.endDate);
          if (!isWithinInterval(expenseDate, { start, end })) {
            return false;
          }
        } catch {
          return false;
        }
      }

      // Search filter
      if (filters.searchQuery) {
        const query = filters.searchQuery.toLowerCase();
        return (
          expense.description.toLowerCase().includes(query) ||
          expense.category.toLowerCase().includes(query)
        );
      }

      return true;
    }).sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime());
  }, [expenses, filters]);

  const handleDelete = (id: string) => {
    if (deleteConfirm === id) {
      onDelete(id);
      setDeleteConfirm(null);
    } else {
      setDeleteConfirm(id);
      setTimeout(() => setDeleteConfirm(null), 3000);
    }
  };

  return (
    <div className="space-y-6">
      {/* Filters */}
      <Card>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="label">Search</label>
            <input
              type="text"
              className="input"
              placeholder="Search expenses..."
              value={filters.searchQuery || ''}
              onChange={e => setFilters(prev => ({ ...prev, searchQuery: e.target.value }))}
            />
          </div>

          <div>
            <label className="label">Category</label>
            <select
              className="input"
              value={filters.category || 'All'}
              onChange={e => setFilters(prev => ({ ...prev, category: e.target.value as ExpenseCategory | 'All' }))}
            >
              {categories.map(cat => (
                <option key={cat.value} value={cat.value}>
                  {cat.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="label">Date Range</label>
            <div className="flex gap-2">
              <input
                type="date"
                className="input flex-1"
                value={filters.startDate || ''}
                onChange={e => setFilters(prev => ({ ...prev, startDate: e.target.value }))}
              />
              <input
                type="date"
                className="input flex-1"
                value={filters.endDate || ''}
                onChange={e => setFilters(prev => ({ ...prev, endDate: e.target.value }))}
              />
            </div>
          </div>
        </div>

        {(filters.category !== 'All' || filters.searchQuery || filters.startDate || filters.endDate) && (
          <div className="mt-4">
            <Button
              variant="secondary"
              onClick={() => setFilters({ category: 'All', searchQuery: '' })}
            >
              Clear Filters
            </Button>
          </div>
        )}
      </Card>

      {/* Expense List */}
      <Card>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold text-gray-900">
            Expenses ({filteredExpenses.length})
          </h2>
        </div>

        {filteredExpenses.length === 0 ? (
          <div className="text-center py-12">
            <p className="text-gray-500 text-lg">No expenses found</p>
            <p className="text-gray-400 mt-2">
              {expenses.length === 0
                ? 'Add your first expense to get started'
                : 'Try adjusting your filters'}
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {filteredExpenses.map(expense => (
              <div
                key={expense.id}
                className="flex items-center justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
              >
                <div className="flex-1">
                  <div className="flex items-center gap-3">
                    <span className="text-2xl">{categoryIcons[expense.category]}</span>
                    <div>
                      <h3 className="font-semibold text-gray-900">{expense.description}</h3>
                      <div className="flex items-center gap-3 mt-1 text-sm text-gray-500">
                        <span>{expense.category}</span>
                        <span>•</span>
                        <span>{formatDate(expense.date)}</span>
                      </div>
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-4">
                  <span className="text-lg font-semibold text-gray-900">
                    {formatCurrency(expense.amount)}
                  </span>

                  <div className="flex gap-2">
                    <button
                      onClick={() => onEdit(expense)}
                      className="px-3 py-1 text-sm text-primary-600 hover:bg-primary-50 rounded transition-colors"
                    >
                      Edit
                    </button>
                    <button
                      onClick={() => handleDelete(expense.id)}
                      className={`px-3 py-1 text-sm rounded transition-colors ${
                        deleteConfirm === expense.id
                          ? 'bg-danger-500 text-white'
                          : 'text-danger-600 hover:bg-danger-50'
                      }`}
                    >
                      {deleteConfirm === expense.id ? 'Confirm?' : 'Delete'}
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
