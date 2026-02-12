import { useState, useEffect } from 'react';
import { ShoppingBag, Calendar, DollarSign, Package } from 'lucide-react';
import client from '../api/client';

interface SaleDetail {
  id: number;
  id_producto: number;
  producto: {
    nombre: string;
  };
  cantidad: number;
  precio_unitario: number;
  subtotal: number;
}

interface Sale {
  id: number;
  fecha: string;
  total: number;
  detalles: SaleDetail[];
}

interface Customer {
  id: number;
  nombre: string;
  email: string;
  puntos_fidelidad: number;
}

interface CustomerDetailsModalProps {
  isOpen: boolean;
  onClose: () => void;
  customer: Customer;
}

export default function CustomerDetailsModal({ isOpen, onClose, customer }: CustomerDetailsModalProps) {
  const [history, setHistory] = useState<Sale[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedSale, setSelectedSale] = useState<Sale | null>(null);

  useEffect(() => {
    if (isOpen) {
      fetchHistory();
      setSelectedSale(null); // Reset when reopening
    }
  }, [isOpen, customer.id]);

  const fetchHistory = async () => {
    setLoading(true);
    try {
      const response = await client.get(`/clientes/${customer.id}/historial`);
      setHistory(response.data);
    } catch (error) {
      console.error('Error fetching customer history:', error);
    } finally {
      setLoading(false);
    }
  };

  const totalSpent = history.reduce((sum, sale) => sum + sale.total, 0);
  const totalOrders = history.length;

  // Extract unique products
  const productsBought = Array.from(new Set(
    history.flatMap(sale => sale.detalles?.map(d => d.producto?.nombre) || [])
  )).slice(0, 5);

  if (!isOpen) return null;

  return (
    <dialog open>
      <article style={{ maxWidth: '800px', width: '90%' }}>
        <header>
          <a href="#close" aria-label="Close" className="close" onClick={onClose}></a>
          Detalles del Cliente: {customer.nombre}
        </header>

        <div className="grid">
          <article>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <DollarSign size={20} color="var(--pico-primary)" />
              <div>
                <small>Total Gastado</small>
                <div style={{ fontSize: '1.2rem', fontWeight: 'bold' }}>${totalSpent.toLocaleString()}</div>
              </div>
            </div>
          </article>
          <article>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <ShoppingBag size={20} color="var(--pico-primary)" />
              <div>
                <small>Total Pedidos</small>
                <div style={{ fontSize: '1.2rem', fontWeight: 'bold' }}>{totalOrders}</div>
              </div>
            </div>
          </article>
          <article>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <Package size={20} color="var(--pico-primary)" />
              <div>
                <small>Puntos acumulados</small>
                <div style={{ fontSize: '1.2rem', fontWeight: 'bold' }}>{customer.puntos_fidelidad}</div>
              </div>
            </div>
          </article>
        </div>

        <div>
          <h5>Últimos Productos Comprados</h5>
          <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap', marginBottom: '20px' }}>
            {productsBought.length > 0 ? productsBought.map((p, i) => (
              <span key={i} className="badge secondary outline" style={{ padding: '2px 8px', borderRadius: '4px', border: '1px solid var(--pico-secondary)', fontSize: '0.8rem' }}>
                {p}
              </span>
            )) : <small>Sin compras registradas</small>}
          </div>
        </div>

        {selectedSale ? (
          <div style={{ padding: '20px', border: '1px solid var(--pico-muted-border-color)', borderRadius: '8px', backgroundColor: 'var(--pico-background-color)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '15px' }}>
              <h5 style={{ margin: 0 }}>Detalle de Venta #{selectedSale.id}</h5>
              <button className="outline" onClick={() => setSelectedSale(null)} style={{ padding: '2px 10px', fontSize: '0.8rem', marginBottom: 0 }}>Cerrar Ticket</button>
            </div>
            <div style={{ marginBottom: '15px', fontSize: '0.9rem' }}>
              <strong>Fecha:</strong> {new Date(selectedSale.fecha).toLocaleString()}<br />
              <strong>Cliente:</strong> {customer.nombre}
            </div>
            <table className="striped">
              <thead>
                <tr>
                  <th>Producto</th>
                  <th>Cant.</th>
                  <th>Precio</th>
                  <th>Subtotal</th>
                </tr>
              </thead>
              <tbody>
                {selectedSale.detalles?.map((d, i) => (
                  <tr key={i}>
                    <td>{d.producto?.nombre}</td>
                    <td>{d.cantidad}</td>
                    <td>${d.precio_unitario.toLocaleString()}</td>
                    <td>${d.subtotal.toLocaleString()}</td>
                  </tr>
                ))}
                {(!selectedSale.detalles || selectedSale.detalles.length === 0) && (
                  <tr>
                    <td colSpan={4} style={{ textAlign: 'center' }}>No hay detalles disponibles para esta venta</td>
                  </tr>
                )}
              </tbody>
              <tfoot>
                <tr>
                  <th colSpan={3} style={{ textAlign: 'right' }}>Total:</th>
                  <th>${selectedSale.total.toLocaleString()}</th>
                </tr>
              </tfoot>
            </table>
          </div>
        ) : (
          <div>
            <h5>Historial de Ventas</h5>
            {loading ? (
              <div aria-busy="true">Cargando historial...</div>
            ) : (
              <figure style={{ maxHeight: '300px', overflowY: 'auto' }}>
                <table className="striped">
                  <thead>
                    <tr>
                      <th>Fecha</th>
                      <th>ID Venta</th>
                      <th>Total</th>
                      <th>Acciones</th>
                    </tr>
                  </thead>
                  <tbody>
                    {history.map(sale => (
                      <tr key={sale.id}>
                        <td>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                            <Calendar size={14} />
                            {new Date(sale.fecha).toLocaleDateString()}
                          </div>
                        </td>
                        <td>#{sale.id}</td>
                        <td>${sale.total.toLocaleString()}</td>
                        <td>
                          <button
                            className="outline"
                            onClick={() => setSelectedSale(sale)}
                            style={{ padding: '0.2rem 0.5rem', fontSize: '0.8rem' }}
                          >
                            Ver Ticket
                          </button>
                        </td>
                      </tr>
                    ))}
                    {history.length === 0 && (
                      <tr>
                        <td colSpan={4} style={{ textAlign: 'center' }}>No hay ventas registradas</td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </figure>
            )}
          </div>
        )}

        <footer>
          <button className="secondary" onClick={onClose}>Cerrar</button>
        </footer>
      </article>
    </dialog>
  );
}
