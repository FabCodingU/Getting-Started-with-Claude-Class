export type ExpenseCategory = 'Food' | 'Transportation' | 'Entertainment' | 'Shopping' | 'Bills' | 'Housing' | 'Other';
export interface Expense {
  id: string;
  date: string; // ISO string format
  amount: number;
  category: ExpenseCategory;
  description: string;
  createdAt: string;
  updatedAt: string;
}

export interface ExpenseFormData {
  date: string;
  amount: string;
  category: ExpenseCategory;
  description: string;
}

export interface ExpenseFilters {
  startDate?: string;
  endDate?: string;
  category?: ExpenseCategory | 'All';
  searchQuery?: string;
}

export interface ExpenseSummary {
  totalSpending: number;
  monthlySpending: number;
  categorySummary: CategorySummary[];
  expenseCount: number;
}

export interface CategorySummary {
  category: ExpenseCategory;
  total: number;
  percentage: number;
  count: number;
}

export interface ChartData {
  name: string;
  value: number;
}
