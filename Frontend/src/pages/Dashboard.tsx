import { useAuth } from '../context/AuthContext';
import {
  LayoutDashboard,
  Package,
  ShoppingCart,
  Users,
  LogOut,
  Bell,
  UserCog,
  Truck
} from 'lucide-react';
import { useState, useMemo } from 'react';
import Inventory from './Inventory';
import UserManagement from '../components/UserManagement';
import Customers from './Customers';
import Sales from './Sales';
import Statistics from './Statistics';
import Purchases from './Purchases';

export default function Dashboard() {
  const { user, logout } = useAuth();
  const [activeTab, setActiveTab] = useState('Sales');

  const navItems = useMemo(() => {
    const items = [
      { name: 'Sales', icon: ShoppingCart },
      { name: 'Inventory', icon: Package },
      { name: 'Customers', icon: Users },
    ];

    if (user?.role === 'ADMIN' || user?.role === 'GERENTE') {
      items.unshift({ name: 'Statistics', icon: LayoutDashboard });
      items.push({ name: 'Purchases', icon: Truck });
      items.push({ name: 'Users', icon: UserCog });
    }

    return items;
  }, [user?.role]);

  const renderContent = () => {
    switch (activeTab) {
      case 'Statistics':
        return <Statistics />;
      case 'Inventory':
        return <Inventory />;
      case 'Users':
        return <UserManagement />;
      case 'Customers':
        return <Customers />;
      case 'Sales':
        return <Sales />;
      case 'Purchases':
        return <Purchases />;
      default:
        return (
          <article style={{ minHeight: '300px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <p>El contenido para {activeTab} aparecerá aquí.</p>
          </article>
        );
    }
  };

  return (
    <div className="container-fluid" style={{ display: 'flex', minHeight: '100vh' }}>
      {/* Sidebar - Ahora Fijo */}
      <aside style={{
        width: '250px',
        padding: '20px',
        borderRight: '1px solid var(--pico-muted-border-color)',
        display: 'flex',
        flexDirection: 'column',
        position: 'fixed',
        left: 0,
        top: 0,
        bottom: 0,
        height: '100vh',
        overflowY: 'auto'
      }}>
        <hgroup>
          <h3>PartsFast</h3>
          <p>Sistema Admin ({user?.role})</p>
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
                    {item.name === 'Statistics' ? 'Estadísticas' :
                      item.name === 'Inventory' ? 'Inmventario' :
                        item.name === 'Sales' ? 'Ventas' :
                          item.name === 'Customers' ? 'Clientes' :
                            item.name === 'Purchases' ? 'Suministros' :
                              item.name === 'Users' ? 'Usuarios' : item.name}
                  </button>
                </li>
              );
            })}
          </ul>
        </nav>

        <footer style={{ marginTop: 'auto', paddingTop: '20px', borderTop: '1px solid var(--pico-muted-border-color)' }}>
          <div style={{ marginBottom: '10px' }}>
            <strong>{user?.username || 'Usuario'}</strong>
          </div>
          <button
            className="secondary outline"
            onClick={logout}
            style={{ width: '100%', display: 'flex', gap: '10px', alignItems: 'center', justifyContent: 'center' }}
          >
            <LogOut size={16} />
            Cerrar Sesión
          </button>
        </footer>
      </aside>

      {/* Main Content - Ajustado por el sidebar fijo */}
      <main style={{
        flex: 1,
        padding: '20px',
        marginLeft: '250px',
        minHeight: '100vh',
        backgroundColor: 'var(--pico-background-color)'
      }}>
        <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '40px' }}>
          <h2>{activeTab === 'Statistics' ? 'Panel de Estadísticas' :
            activeTab === 'Inventory' ? 'Inventario de Productos' :
              activeTab === 'Sales' ? 'Punto de Venta' :
                activeTab === 'Customers' ? 'Directorio de Clientes' :
                  activeTab === 'Purchases' ? 'Gestión de Suministros (Compras)' :
                    activeTab === 'Users' ? 'Gestión de Usuarios' : activeTab}</h2>
          <div style={{ display: 'flex', gap: '20px', alignItems: 'center' }}>
            <input type="search" placeholder="Buscar..." style={{ marginBottom: 0 }} />
            <Bell size={24} />
          </div>
        </header>

        <div style={{ marginTop: '20px' }}>
          {renderContent()}
        </div>
      </main>
    </div>
  );
}
