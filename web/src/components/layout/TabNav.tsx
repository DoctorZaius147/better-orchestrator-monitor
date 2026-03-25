export type TabId = 'jobs' | 'transactions' | 'triggers' | 'failed' | 'machines'

const TABS: { id: TabId; label: string }[] = [
  { id: 'jobs', label: 'Jobs' },
  { id: 'transactions', label: 'Transactions' },
  { id: 'triggers', label: 'Triggers' },
  { id: 'failed', label: 'Failed Transactions' },
  { id: 'machines', label: 'Machines' },
]

export function TabNav({
  active,
  onChange,
}: {
  active: TabId
  onChange: (id: TabId) => void
}) {
  return (
    <nav className="flex gap-1 px-4 bg-white border-b border-gray-200">
      {TABS.map((tab) => (
        <button
          key={tab.id}
          onClick={() => onChange(tab.id)}
          className={`px-4 py-2.5 text-sm font-medium border-b-2 -mb-px transition-colors ${
            active === tab.id
              ? 'border-brand text-brand'
              : 'border-transparent text-gray-500 hover:text-gray-800 hover:border-gray-300'
          }`}
        >
          {tab.label}
        </button>
      ))}
    </nav>
  )
}
