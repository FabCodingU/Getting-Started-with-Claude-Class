# 💰 Expense Tracker

A modern, professional expense tracking application built with Next.js 14, TypeScript, and Tailwind CSS. Track your personal finances with an intuitive interface, powerful filtering, and insightful analytics.

![Next.js](https://img.shields.io/badge/Next.js-14-black)
![TypeScript](https://img.shields.io/badge/TypeScript-5.5-blue)
![Tailwind CSS](https://img.shields.io/badge/Tailwind-3.4-38bdf8)

## ✨ Features

### Core Functionality
- ✅ **Add Expenses** - Record expenses with date, amount, category, and description
- ✅ **Edit Expenses** - Modify existing expense entries
- ✅ **Delete Expenses** - Remove expenses with confirmation
- ✅ **Search & Filter** - Find expenses by keyword, category, or date range
- ✅ **Data Persistence** - All data saved locally using localStorage

### Dashboard & Analytics
- 📊 **Summary Cards** - View total spending, monthly spending, and top category
- 📈 **Visual Charts** - Pie chart showing spending distribution by category
- 💡 **Category Breakdown** - See detailed spending by category with percentages
- 🎯 **Real-time Updates** - All statistics update instantly

### User Experience
- 🎨 **Modern UI** - Clean, professional design with smooth animations
- 📱 **Fully Responsive** - Works seamlessly on desktop, tablet, and mobile
- ⌨️ **Form Validation** - Comprehensive input validation with error messages
- 🗓️ **Date Picker** - Easy date selection for expense entries
- 💾 **CSV Export** - Export all expenses to CSV for external analysis
- ⚡ **Fast Performance** - Optimized Next.js build for quick loading

### Categories
- 🍔 **Food** - Restaurant meals, groceries, snacks
- 🚗 **Transportation** - Gas, public transit, ride-sharing
- 🎬 **Entertainment** - Movies, concerts, streaming services
- 🛍️ **Shopping** - Clothing, electronics, general purchases
- 📄 **Bills** - Utilities, rent, subscriptions
- 📦 **Other** - Miscellaneous expenses

## 🚀 Getting Started

### Prerequisites
- Node.js 18+ installed on your machine
- npm or yarn package manager

### Installation

1. **Navigate to the project directory:**
   ```bash
   cd expense-tracker
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Run the development server:**
   ```bash
   npm run dev
   ```

4. **Open your browser and visit:**
   ```
   http://localhost:3000
   ```

The application will start in development mode with hot-reloading enabled.

## 🏗️ Build for Production

To create an optimized production build:

```bash
npm run build
```

To run the production build locally:

```bash
npm run start
```

## 📖 How to Use

### Adding an Expense

1. Click the **"Add Expense"** button in the top-right corner
2. Fill in the expense details:
   - **Date**: Select the date of the expense (defaults to today)
   - **Amount**: Enter the amount in dollars (must be greater than 0)
   - **Category**: Choose from 6 categories
   - **Description**: Add a brief description
3. Click **"Add Expense"** to save

### Viewing Expenses

- **Dashboard Tab**: View summary cards, charts, and category breakdown
- **All Expenses Tab**: See a detailed list of all expenses

### Filtering Expenses

In the "All Expenses" tab:
- **Search**: Type keywords to search descriptions and categories
- **Category Filter**: Select a specific category or view all
- **Date Range**: Set start and end dates to filter by time period
- Click **"Clear Filters"** to reset all filters

### Editing an Expense

1. Find the expense in the list
2. Click the **"Edit"** button
3. Modify the details in the form
4. Click **"Update Expense"** to save changes

### Deleting an Expense

1. Find the expense in the list
2. Click the **"Delete"** button
3. Click **"Confirm?"** to permanently delete (you have 3 seconds to confirm)

### Exporting Data

1. Click the **"Export CSV"** button in the top-right corner
2. Your browser will download a CSV file with all expenses
3. Open in Excel, Google Sheets, or any spreadsheet application

## 🏗️ Project Structure

```
expense-tracker/
├── app/
│   ├── globals.css          # Global styles and Tailwind directives
│   ├── layout.tsx            # Root layout with ExpenseProvider
│   └── page.tsx              # Main application page
├── components/
│   ├── Button.tsx            # Reusable button component
│   ├── Card.tsx              # Card container component
│   ├── Dashboard.tsx         # Dashboard with summary cards
│   ├── ExpenseChart.tsx      # Pie chart visualization
│   ├── ExpenseForm.tsx       # Form for adding/editing expenses
│   ├── ExpenseList.tsx       # List view with filters
│   ├── Input.tsx             # Form input component
│   ├── Modal.tsx             # Modal dialog component
│   └── Select.tsx            # Select dropdown component
├── lib/
│   ├── ExpenseContext.tsx    # React Context for state management
│   ├── storage.ts            # localStorage utilities
│   └── utils.ts              # Helper functions and calculations
├── types/
│   └── index.ts              # TypeScript type definitions
├── package.json              # Dependencies and scripts
├── tailwind.config.ts        # Tailwind CSS configuration
├── tsconfig.json             # TypeScript configuration
└── next.config.js            # Next.js configuration
```

## 🛠️ Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Charts**: Recharts
- **Date Handling**: date-fns
- **State Management**: React Context API
- **Data Persistence**: localStorage API

## 🎨 Design Features

### Color Scheme
- **Primary**: Blue (#0284c7) - Professional and trustworthy
- **Success**: Green (#22c55e) - Positive actions
- **Danger**: Red (#ef4444) - Destructive actions
- **Neutral**: Gray scale - Clean and modern

### Responsive Breakpoints
- **Mobile**: < 768px
- **Tablet**: 768px - 1024px
- **Desktop**: > 1024px

### Accessibility
- Semantic HTML elements
- Keyboard navigation support
- Focus states for interactive elements
- ARIA labels where appropriate

## 💾 Data Storage

All expense data is stored locally in your browser using the **localStorage API**:

- Data persists across browser sessions
- No server or database required
- Privacy-first approach (data never leaves your device)
- Maximum storage: ~5-10MB depending on browser

**Note**: Clearing browser data will delete all expenses. Use the CSV export feature to backup your data regularly.

## 🔒 Privacy & Security

- ✅ All data stored locally on your device
- ✅ No external API calls or data transmission
- ✅ No user tracking or analytics
- ✅ No authentication required

## 📝 Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Create production build
- `npm run start` - Run production server
- `npm run lint` - Run ESLint

## 🐛 Troubleshooting

### App not loading?
- Clear browser cache and localStorage
- Ensure you're using a modern browser (Chrome, Firefox, Safari, Edge)
- Check browser console for errors

### Data not persisting?
- Make sure localStorage is enabled in your browser
- Check if you're in private/incognito mode (localStorage may be disabled)

### CSV export not working?
- Ensure pop-ups are not blocked in your browser
- Try a different browser if issues persist

## 🚀 Future Enhancements

Potential features for future versions:
- 📱 PWA support for offline usage
- 🔄 Data sync across devices
- 📊 More chart types (line charts, bar charts)
- 🏷️ Custom categories
- 💰 Budget tracking and alerts
- 📅 Recurring expenses
- 🌙 Dark mode
- 🌍 Multi-currency support

## 📄 License

MIT License - feel free to use this project for personal or commercial purposes.

## 🙏 Acknowledgments

Built with modern web technologies and best practices for a production-ready expense tracking solution.

---

**Ready to start tracking your expenses?** Run `npm run dev` and open http://localhost:3000 to get started!
