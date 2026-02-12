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
import { useState, useMemo, useEffect } from 'react';
import client from '../api/client';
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
      items.unshift({ name: 'Dashboard', icon: LayoutDashboard });
      items.push({ name: 'Purchases', icon: Truck });
      items.push({ name: 'Users', icon: UserCog });
    }

    return items;
  }, [user?.role]);

  const [alertas, setAlertas] = useState<any[]>([]);
  const [showNotifications, setShowNotifications] = useState(false);

  const fetchAlertas = async () => {
    try {
      const resp = await client.get('/reportes/alertas-activas');
      setAlertas(resp.data);
    } catch (e) { console.error(e); }
  };

  useEffect(() => {
    if (user?.role === 'ADMIN' || user?.role === 'GERENTE') {
      fetchAlertas();
    }
  }, [user]);

  const renderContent = () => {
    switch (activeTab) {
      case 'Dashboard':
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
        overflowY: 'auto',
        backgroundColor: 'var(--pico-sidebar-bg)'
      }}>
        <hgroup>
          <h3 style={{ fontSize: '1.2rem', fontWeight: 'bold', color: 'var(--pico-primary)' }}>AUTO CARE MARGARITA</h3>
          <p style={{ fontSize: '0.8rem', color: 'var(--pico-muted-color)' }}>Sistema Admin ({user?.role})</p>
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
                    {item.name === 'Dashboard' ? 'Dashboard' :
                      item.name === 'Inventory' ? 'Inventario' :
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
          <h2>{activeTab === 'Dashboard' ? 'Dashboard' :
            activeTab === 'Inventory' ? 'Inventario de Productos' :
              activeTab === 'Sales' ? 'Punto de Venta' :
                activeTab === 'Customers' ? 'Directorio de Clientes' :
                  activeTab === 'Purchases' ? 'Gestión de Suministros (Compras)' :
                    activeTab === 'Users' ? 'Gestión de Usuarios' : activeTab}</h2>
          <div style={{ display: 'flex', gap: '20px', alignItems: 'center' }}>
            <div style={{ position: 'relative' }}>
              <button
                className="outline secondary"
                onClick={() => {
                  const el = document.getElementById('user-menu');
                  if (el) el.style.display = el.style.display === 'block' ? 'none' : 'block';
                }}
                style={{
                  margin: 0,
                  padding: '5px 15px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '10px',
                  border: 'none',
                  backgroundColor: 'transparent'
                }}
              >
                <strong>{user?.username || 'Usuario'}</strong>
                <UserCog size={20} />
              </button>
              <div id="user-menu" style={{
                display: 'none',
                position: 'absolute',
                top: '100%',
                right: 0,
                width: '200px',
                backgroundColor: 'var(--pico-card-bg)',
                border: '1px solid var(--pico-muted-border-color)',
                borderRadius: '8px',
                boxShadow: 'var(--pico-box-shadow)',
                zIndex: 1000,
                padding: '10px'
              }}>
                <button
                  className="secondary outline"
                  onClick={logout}
                  style={{ width: '100%', display: 'flex', gap: '10px', alignItems: 'center', justifyContent: 'center', margin: 0 }}
                >
                  <LogOut size={16} />
                  Cerrar Sesión
                </button>
              </div>
            </div>

            <div style={{ position: 'relative', cursor: 'pointer' }} onClick={() => setShowNotifications(!showNotifications)}>
              <Bell size={24} />
              {alertas.length > 0 && (
                <span style={{
                  position: 'absolute',
                  top: '-5px',
                  right: '-5px',
                  backgroundColor: 'var(--pico-del-color)',
                  color: 'white',
                  borderRadius: '50%',
                  width: '18px',
                  height: '18px',
                  fontSize: '10px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontWeight: 'bold'
                }}>
                  {alertas.length}
                </span>
              )}

              {showNotifications && (
                <div style={{
                  position: 'absolute',
                  top: '100%',
                  right: 0,
                  width: '300px',
                  backgroundColor: 'var(--pico-card-bg)',
                  border: '1px solid var(--pico-muted-border-color)',
                  borderRadius: '8px',
                  boxShadow: 'var(--pico-box-shadow)',
                  zIndex: 1000,
                  padding: '10px'
                }}>
                  <h6 style={{ margin: '0 0 10px 0', fontSize: '0.9rem', color: 'var(--pico-heading-color)' }}>Alertas de Stock Bajo</h6>
                  {alertas.length === 0 ? (
                    <p style={{ fontSize: '0.8rem', margin: 0, color: 'var(--pico-muted-color)' }}>No hay alertas activas</p>
                  ) : (
                    <ul style={{ padding: 0, margin: 0, listStyle: 'none' }}>
                      {alertas.slice(0, 5).map((a, i) => (
                        <li key={i} style={{
                          padding: '8px 0',
                          borderBottom: i < 4 ? '1px solid var(--pico-muted-border-color)' : 'none',
                          fontSize: '0.8rem'
                        }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                            <strong style={{ color: 'var(--pico-card-text)' }}>{a.producto}</strong>
                            <span style={{ color: 'var(--pico-del-color)', fontWeight: 'bold' }}>{a.cantidad_actual} u.</span>
                          </div>
                          <small style={{ color: 'var(--pico-muted-color)' }}>Mínimo: {a.stock_minimo}</small>
                        </li>
                      ))}
                    </ul>
                  )}
                  <div style={{ textAlign: 'center', marginTop: '10px', paddingTop: '10px', borderTop: '1px solid var(--pico-muted-border-color)' }}>
                    <button className="outline" style={{ fontSize: '0.7rem', padding: '2px 10px', margin: 0 }} onClick={() => setActiveTab('Inventory')}>
                      Gestionar Inventario
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </header>

        <div style={{ marginTop: '20px' }}>
          {renderContent()}
        </div>
      </main>
    </div>
  );
}
