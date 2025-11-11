import { Expense, ExpenseSummary, CategorySummary, ExpenseCategory } from '@/types';
import { format, startOfMonth, endOfMonth, isWithinInterval, parseISO } from 'date-fns';

export const formatCurrency = (amount: number): string => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(amount);
};

export const formatDate = (date: string): string => {
  try {
    return format(parseISO(date), 'MMM dd, yyyy');
  } catch {
    return date;
  }
};

export const generateId = (): string => {
  return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
};

export const calculateExpenseSummary = (expenses: Expense[]): ExpenseSummary => {
  const now = new Date();
  const monthStart = startOfMonth(now);
  const monthEnd = endOfMonth(now);

  // Calculate total spending
  const totalSpending = expenses.reduce((sum, expense) => sum + expense.amount, 0);

  // Calculate monthly spending
  const monthlyExpenses = expenses.filter(expense => {
    try {
      const expenseDate = parseISO(expense.date);
      return isWithinInterval(expenseDate, { start: monthStart, end: monthEnd });
    } catch {
      return false;
    }
  });

  const monthlySpending = monthlyExpenses.reduce((sum, expense) => sum + expense.amount, 0);

  // Calculate category summary
  const categoryTotals: Record<ExpenseCategory, number> = {
    Food: 0,
    Transportation: 0,
    Entertainment: 0,
    Shopping: 0,
    Bills: 0,
    Housing: 0,
    Other: 0,
  };

  const categoryCounts: Record<ExpenseCategory, number> = {
    Food: 0,
    Transportation: 0,
    Entertainment: 0,
    Shopping: 0,
    Bills: 0,
    Housing: 0,
    Other: 0,
  };

  expenses.forEach(expense => {
    categoryTotals[expense.category] += expense.amount;
    categoryCounts[expense.category] += 1;
  });

  const categorySummary: CategorySummary[] = (Object.keys(categoryTotals) as ExpenseCategory[])
    .map(category => ({
      category,
      total: categoryTotals[category],
      percentage: totalSpending > 0 ? (categoryTotals[category] / totalSpending) * 100 : 0,
      count: categoryCounts[category],
    }))
    .filter(summary => summary.total > 0)
    .sort((a, b) => b.total - a.total);

  return {
    totalSpending,
    monthlySpending,
    categorySummary,
    expenseCount: expenses.length,
  };
};

export const exportToCSV = (expenses: Expense[]): void => {
  const headers = ['Date', 'Category', 'Amount', 'Description'];
  const rows = expenses.map(expense => [
    formatDate(expense.date),
    expense.category,
    expense.amount.toFixed(2),
    expense.description,
  ]);

  const csvContent = [
    headers.join(','),
    ...rows.map(row => row.map(cell => `"${cell}"`).join(',')),
  ].join('\n');

  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
  const link = document.createElement('a');
  const url = URL.createObjectURL(blob);

  link.setAttribute('href', url);
  link.setAttribute('download', `expenses-${format(new Date(), 'yyyy-MM-dd')}.csv`);
  link.style.visibility = 'hidden';

  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
};

export const categoryColors: Record<ExpenseCategory, string> = {
  Food: '#ef4444',
  Transportation: '#f59e0b',
  Entertainment: '#8b5cf6',
  Shopping: '#ec4899',
  Bills: '#3b82f6',
  Housing: '#ec4848ff',
  Other: '#6b7280',
};

export const categoryIcons: Record<ExpenseCategory, string> = {
  Food: '🍔',
  Transportation: '🚗',
  Entertainment: '🎬',
  Shopping: '🛍️',
  Bills: '📄',
  Housing: '🏠',
  Other: '📦',
};
