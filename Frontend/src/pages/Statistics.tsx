import { useState, useEffect } from 'react';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer
} from 'recharts';
import { TrendingUp, Package, Users, ShoppingBag, Star, DollarSign } from 'lucide-react';
import client from '../api/client';

interface Resumen {
  ingresos_hoy: number;
  ordenes_hoy: number;
  stock_bajo: number;
  nuevos_clientes_7d: number;
}

interface VentasData {
  periodo: string;
  total: number;
  ventas_count: number;
}

interface Destacados {
  mas_vendido: { nombre: string; valor: number } | null;
  mas_rentable: { nombre: string; valor: number } | null;
}

export default function Statistics() {
  const [resumen, setResumen] = useState<Resumen | null>(null);
  const [ventasData, setVentasData] = useState<VentasData[]>([]);
  const [destacados, setDestacados] = useState<Destacados | null>(null);
  const [periodo, setPeriodo] = useState<'diario' | 'semanal' | 'mensual'>('diario');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, [periodo]);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [resumenRes, ventasRes, destacadosRes] = await Promise.all([
        client.get('/reportes/resumen'),
        client.get(`/reportes/ventas?periodo=${periodo}`),
        client.get('/reportes/destacados')
      ]);
      setResumen(resumenRes.data);
      setVentasData(ventasRes.data);
      setDestacados(destacadosRes.data);
    } catch (error) {
      console.error('Error fetching statistics:', error);
    } finally {
      setLoading(false);
    }
  };

  const cards = [
    {
      title: 'Ingresos Hoy',
      value: `$${resumen?.ingresos_hoy.toLocaleString() || '0'}`,
      icon: DollarSign,
      color: 'var(--pico-ins-color)',
      footer: 'Actualizado ahora'
    },
    {
      title: 'Órdenes Hoy',
      value: resumen?.ordenes_hoy || '0',
      icon: ShoppingBag,
      color: 'var(--pico-primary-background)',
      footer: 'Ventas procesadas'
    },
    {
      title: 'Stock Bajo',
      value: resumen?.stock_bajo || '0',
      icon: Package,
      color: 'var(--pico-del-color)',
      footer: 'Requieren atención'
    },
    {
      title: 'Nuevos Clientes',
      value: `+${resumen?.nuevos_clientes_7d || '0'}`,
      icon: Users,
      color: 'var(--pico-secondary-background)',
      footer: 'Últimos 7 días'
    }
  ];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      {/* Cards Row */}
      <div className="grid">
        {cards.map((card, i) => {
          const Icon = card.icon;
          return (
            <article key={i} style={{ margin: 0 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                  <small style={{ color: 'var(--pico-muted-color)', textTransform: 'uppercase', fontWeight: 'bold' }}>
                    {card.title}
                  </small>
                  <h2 style={{ margin: '0.5rem 0' }}>{card.value}</h2>
                </div>
                <div style={{
                  backgroundColor: card.color,
                  color: 'white',
                  padding: '10px',
                  borderRadius: '12px',
                  opacity: 0.8
                }}>
                  <Icon size={24} />
                </div>
              </div>
              <footer style={{ fontSize: '0.8rem', color: 'var(--pico-muted-color)' }}>
                {card.footer}
              </footer>
            </article>
          )
        })}
      </div>

      {/* Main Stats Area */}
      <div className="grid" style={{ gridTemplateColumns: '2fr 1fr', gap: '2rem' }}>
        {/* Sales Chart */}
        <article style={{ margin: 0 }}>
          <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <TrendingUp size={20} />
              <strong>Tendencia de Ventas</strong>
            </div>
            <select
              value={periodo}
              onChange={(e) => setPeriodo(e.target.value as any)}
              style={{ width: 'auto', marginBottom: 0, padding: '2px 10px' }}
            >
              <option value="diario">Diario</option>
              <option value="semanal">Semanal</option>
              <option value="mensual">Mensual</option>
            </select>
          </header>

          <div style={{ height: '300px', width: '100%', marginTop: '1rem' }}>
            {loading ? (
              <div aria-busy="true" style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                Cargando datos...
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={ventasData}>
                  <defs>
                    <linearGradient id="colorTotal" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="var(--pico-primary)" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="var(--pico-primary)" stopOpacity={0} />
                    </linearGradient>
                    <linearGradient id="colorBeneficio" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="var(--pico-ins-color)" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="var(--pico-ins-color)" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="var(--pico-muted-border-color)" />
                  <XAxis
                    dataKey="periodo"
                    stroke="var(--pico-muted-color)"
                    fontSize={12}
                    tickFormatter={(val) => val.split(/[-W]/).slice(-1)[0]}
                  />
                  <YAxis
                    stroke="var(--pico-muted-color)"
                    fontSize={12}
                    tickFormatter={(val) => `$${val}`}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: 'var(--pico-background-color)',
                      border: '1px solid var(--pico-muted-border-color)',
                      borderRadius: '8px'
                    }}
                    formatter={(value: any, name: any) => [
                      `$${Number(value).toLocaleString()}`,
                      name === 'total' ? 'Ingresos Brutos' : 'Beneficio Neto'
                    ]}
                  />
                  <Area
                    type="monotone"
                    dataKey="total"
                    name="total"
                    stroke="var(--pico-primary)"
                    strokeWidth={2}
                    fillOpacity={1}
                    fill="url(#colorTotal)"
                    animationDuration={1500}
                  />
                  <Area
                    type="monotone"
                    dataKey="beneficio"
                    name="beneficio"
                    stroke="var(--pico-ins-color)"
                    strokeWidth={3}
                    fillOpacity={1}
                    fill="url(#colorBeneficio)"
                    animationDuration={2000}
                  />
                </AreaChart>
              </ResponsiveContainer>
            )}
          </div>
        </article>

        {/* Highlight Stats */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
          <article style={{ margin: 0 }}>
            <header style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <Star size={20} color="#FFD700" />
              <strong>Productos Estrella</strong>
            </header>

            <div style={{ marginTop: '1rem' }}>
              <div style={{ marginBottom: '1.5rem' }}>
                <small style={{ color: 'var(--pico-muted-color)' }}>Más Vendido (Cantidad)</small>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '5px' }}>
                  <strong>{destacados?.mas_vendido?.nombre || 'N/A'}</strong>
                  <span className="pips" style={{ backgroundColor: 'var(--pico-primary)', color: 'var(--pico-on-accent)' }}>
                    {destacados?.mas_vendido?.valor || 0} u.
                  </span>
                </div>
              </div>

              <div>
                <small style={{ color: 'var(--pico-muted-color)' }}>Más Rentable (Ingresos)</small>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '5px' }}>
                  <strong>{destacados?.mas_rentable?.nombre || 'N/A'}</strong>
                  <span className="pips" style={{ backgroundColor: 'var(--pico-ins-color)', color: 'white' }}>
                    ${destacados?.mas_rentable?.valor.toLocaleString() || 0}
                  </span>
                </div>
              </div>
            </div>
          </article>

          <article style={{ margin: 0, backgroundColor: 'var(--pico-card-bg)', color: 'var(--pico-card-text)', border: '1px solid var(--pico-muted-border-color)', borderRadius: '8px', padding: '1rem' }}>
            <div style={{ textAlign: 'center' }}>
              <Package size={32} style={{ marginBottom: '10px' }} />
              <p style={{ marginBottom: '5px' }}>Stock Valorizado</p>
              <h3 style={{ color: 'var(--pico-card-text)', margin: 0 }}>$128,450</h3>
              <small style={{ color: 'var(--pico-muted-color)' }}>Total en almacén</small>
            </div>
          </article>
        </div>
      </div>
    </div>
  );
}
