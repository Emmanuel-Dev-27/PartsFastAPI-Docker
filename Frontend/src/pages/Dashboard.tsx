import { useAuth } from '../context/AuthContext';
import {
  LayoutDashboard,
  Package,
  ShoppingCart,
  Users,
  LogOut,
  Search,
  Bell
} from 'lucide-react';
import { useState } from 'react';

export default function Dashboard() {
  const { user, logout } = useAuth();
  const [activeTab, setActiveTab] = useState('Overview');

  const navItems = [
    { name: 'Overview', icon: LayoutDashboard },
    { name: 'Inventory', icon: Package },
    { name: 'Sales', icon: ShoppingCart },
    { name: 'Customers', icon: Users },
  ];

  return (
    <div className="container-fluid" style={{ display: 'flex', minHeight: '100vh' }}>
      {/* Sidebar - using a custom aside style since Pico doesn't enforce a sidebar layout */}
      <aside style={{ width: '250px', padding: '20px', borderRight: '1px solid var(--pico-muted-border-color)' }}>
        <hgroup>
          <h3>PartsFast</h3>
          <p>Admin System</p>
        </hgroup>

        <nav>
          <ul>
            {navItems.map((item) => {
              const Icon = item.icon;
              return (
                <li key={item.name} style={{ listStyle: 'none', marginBottom: '10px' }}>
                  <button
                    className={activeTab === item.name ? '' : 'outline'}
                    onClick={() => setActiveTab(item.name)}
                    style={{ width: '100%', display: 'flex', gap: '10px', alignItems: 'center', justifyContent: 'flex-start' }}
                  >
                    <Icon size={18} />
                    {item.name}
                  </button>
                </li>
              );
            })}
          </ul>
        </nav>

        <footer style={{ marginTop: 'auto', paddingTop: '20px', borderTop: '1px solid var(--pico-muted-border-color)' }}>
          <div style={{ marginBottom: '10px' }}>
            <strong>{user?.username || 'User'}</strong>
          </div>
          <button
            className="secondary outline"
            onClick={logout}
            style={{ width: '100%', display: 'flex', gap: '10px', alignItems: 'center', justifyContent: 'center' }}
          >
            <LogOut size={16} />
            Sign Out
          </button>
        </footer>
      </aside>

      {/* Main Content */}
      <main style={{ flex: 1, padding: '20px' }}>
        <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '40px' }}>
          <h2>{activeTab}</h2>
          <div style={{ display: 'flex', gap: '20px', alignItems: 'center' }}>
            <input type="search" placeholder="Search..." style={{ marginBottom: 0 }} />
            <Bell size={24} />
          </div>
        </header>

        {/* Action Area */}
        <div className="grid">
          <article>
            <header>Total Revenue</header>
            <h3>$45,231.89</h3>
            <footer>+20.1% from last month</footer>
          </article>
          <article>
            <header>Active Orders</header>
            <h3>23</h3>
            <footer>5 pending shipment</footer>
          </article>
          <article>
            <header>Low Stock</header>
            <h3>12</h3>
            <footer>Items require validation</footer>
          </article>
          <article>
            <header>New Customers</header>
            <h3>+48</h3>
            <footer>This week</footer>
          </article>
        </div>

        <article style={{ marginTop: '20px', minHeight: '300px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <p>Content for {activeTab} will appear here.</p>
        </article>
      </main>
    </div>
  );
}
