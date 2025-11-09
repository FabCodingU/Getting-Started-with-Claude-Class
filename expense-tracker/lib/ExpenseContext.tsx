'use client';

import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { Expense, ExpenseFormData } from '@/types';
import { storage } from './storage';
import { generateId } from './utils';

interface ExpenseContextType {
  expenses: Expense[];
  addExpense: (expenseData: ExpenseFormData) => void;
  updateExpense: (id: string, expenseData: ExpenseFormData) => void;
  deleteExpense: (id: string) => void;
  isLoading: boolean;
}

const ExpenseContext = createContext<ExpenseContextType | undefined>(undefined);

export function ExpenseProvider({ children }: { children: React.ReactNode }) {
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  // Load expenses from localStorage on mount
  useEffect(() => {
    const loadExpenses = () => {
      const storedExpenses = storage.getExpenses();
      setExpenses(storedExpenses);
      setIsLoading(false);
    };

    loadExpenses();
  }, []);

  const addExpense = useCallback((expenseData: ExpenseFormData) => {
    const newExpense: Expense = {
      id: generateId(),
      date: expenseData.date,
      amount: parseFloat(expenseData.amount),
      category: expenseData.category,
      description: expenseData.description,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    };

    setExpenses(prev => {
      const updated = [...prev, newExpense];
      storage.saveExpenses(updated);
      return updated;
    });
  }, []);

  const updateExpense = useCallback((id: string, expenseData: ExpenseFormData) => {
    setExpenses(prev => {
      const updated = prev.map(expense => {
        if (expense.id === id) {
          return {
            ...expense,
            date: expenseData.date,
            amount: parseFloat(expenseData.amount),
            category: expenseData.category,
            description: expenseData.description,
            updatedAt: new Date().toISOString(),
          };
        }
        return expense;
      });
      storage.saveExpenses(updated);
      return updated;
    });
  }, []);

  const deleteExpense = useCallback((id: string) => {
    setExpenses(prev => {
      const updated = prev.filter(expense => expense.id !== id);
      storage.saveExpenses(updated);
      return updated;
    });
  }, []);

  return (
    <ExpenseContext.Provider
      value={{
        expenses,
        addExpense,
        updateExpense,
        deleteExpense,
        isLoading,
      }}
    >
      {children}
    </ExpenseContext.Provider>
  );
}

export function useExpenses() {
  const context = useContext(ExpenseContext);
  if (context === undefined) {
    throw new Error('useExpenses must be used within an ExpenseProvider');
  }
  return context;
}
