import { useState, useEffect, useMemo } from 'react';
import { Search, ShoppingCart, Plus, Minus, Trash2, CreditCard, Banknote } from 'lucide-react';
import client from '../api/client';
import ProductDetailsModal from '../components/ProductDetailsModal';

interface Product {
  id: number;
  sku: string;
  nombre: string;
  precio_venta: number;
  stock_actual?: number;
}

interface Customer {
  id: number;
  identificacion: string;
  nombre: string;
  email: string;
}

interface CartItem extends Product {
  quantity: number;
}

export default function Sales() {
  const [searchTerm, setSearchTerm] = useState('');
  const [products, setProducts] = useState<Product[]>([]);
  const [cart, setCart] = useState<CartItem[]>([]);
  const [customerSearch, setCustomerSearch] = useState('');
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [selectedCustomer, setSelectedCustomer] = useState<Customer | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [saleSuccess, setSaleSuccess] = useState(false);
  const [selectedProductDetails, setSelectedProductDetails] = useState<any>(null);

  // New Customer Modal
  const [showCustomerModal, setShowCustomerModal] = useState(false);
  const [newCustomer, setNewCustomer] = useState({
    identificacion: '',
    nombre: '',
    email: '',
    telefono: '',
    direccion: ''
  });

  // Search products
  useEffect(() => {
    const delayDebounceFn = setTimeout(() => {
      if (searchTerm.length > 2) {
        fetchProducts();
      } else {
        setProducts([]);
      }
    }, 300);

    return () => clearTimeout(delayDebounceFn);
  }, [searchTerm]);

  // Search customers
  useEffect(() => {
    const delayDebounceFn = setTimeout(() => {
      if (customerSearch.length > 1) {
        fetchCustomers();
      } else {
        setCustomers([]);
      }
    }, 300);

    return () => clearTimeout(delayDebounceFn);
  }, [customerSearch]);

  const fetchProducts = async () => {
    try {
      const response = await client.get(`/productos/?q=${searchTerm}&limit=10`);
      setProducts(response.data.items);
    } catch (error) {
      console.error('Error fetching products:', error);
    }
  };

  const fetchCustomers = async () => {
    try {
      const response = await client.get(`/clientes?q=${customerSearch}&limit=5`);
      setCustomers(response.data);
    } catch (error) {
      console.error('Error fetching customers:', error);
    }
  };

  const handleRegisterCustomer = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const response = await client.post('/clientes', newCustomer);
      setSelectedCustomer(response.data);
      setShowCustomerModal(false);
      setNewCustomer({ identificacion: '', nombre: '', email: '', telefono: '', direccion: '' });
    } catch (error) {
      console.error('Error registering customer:', error);
      alert('Error al registrar cliente. Verifique los datos.');
    }
  };

  const addToCart = (product: Product) => {
    setCart(prev => {
      const existing = prev.find(item => item.id === product.id);
      if (existing) {
        return prev.map(item =>
          item.id === product.id ? { ...item, quantity: item.quantity + 1 } : item
        );
      }
      return [...prev, { ...product, quantity: 1 }];
    });
    setSearchTerm('');
    setProducts([]);
  };

  const updateQuantity = (id: number, delta: number) => {
    setCart(prev => prev.map(item => {
      if (item.id === id) {
        const newQty = Math.max(1, item.quantity + delta);
        return { ...item, quantity: newQty };
      }
      return item;
    }));
  };

  const removeFromCart = (id: number) => {
    setCart(prev => prev.filter(item => item.id !== id));
  };

  const cartTotal = useMemo(() => {
    return cart.reduce((sum, item) => sum + (item.precio_venta * item.quantity), 0);
  }, [cart]);

  const handleCheckout = async () => {
    if (cart.length === 0) return;
    setIsProcessing(true);
    try {
      const payload = {
        id_cliente: selectedCustomer?.id || null,
        detalles: cart.map(item => ({
          id_producto: item.id,
          cantidad: item.quantity
        }))
      };
      await client.post('/ventas', payload);
      setSaleSuccess(true);
      setCart([]);
      setSelectedCustomer(null);
      setCustomerSearch('');
    } catch (error) {
      console.error('Error processing sale:', error);
      alert('Error al procesar la venta. Verifique el stock.');
    } finally {
      setIsProcessing(false);
    }
  };

  if (saleSuccess) {
    return (
      <article className="text-center" style={{ padding: '3rem' }}>
        <header>
          <div style={{ color: 'var(--pico-ins-color)', marginBottom: '1rem' }}>
            <ShoppingCart size={64} />
          </div>
          <h2>¡Venta Registrada Exitosamente!</h2>
          <p>La transacción ha sido completada y el stock actualizado.</p>
        </header>
        <button onClick={() => setSaleSuccess(false)}>Nueva Venta</button>
      </article>
    );
  }

  return (
    <div className="grid" style={{ gridTemplateColumns: '1fr 350px', gap: '2rem' }}>
      {/* Modal de Registro Rápido de Cliente */}
      <dialog open={showCustomerModal}>
        <article>
          <header>
            <button aria-label="Close" rel="prev" onClick={() => setShowCustomerModal(false)}></button>
            Registro Rápido de Cliente
          </header>
          <form onSubmit={handleRegisterCustomer}>
            <div className="grid">
              <label>
                Identificación (DNI/RUC)
                <input
                  type="text"
                  value={newCustomer.identificacion}
                  onChange={e => setNewCustomer({ ...newCustomer, identificacion: e.target.value })}
                  required
                />
              </label>
              <label>
                Nombre Completo
                <input
                  type="text"
                  value={newCustomer.nombre}
                  onChange={e => setNewCustomer({ ...newCustomer, nombre: e.target.value })}
                  required
                />
              </label>
            </div>
            <div className="grid">
              <label>
                Email
                <input
                  type="email"
                  value={newCustomer.email}
                  onChange={e => setNewCustomer({ ...newCustomer, email: e.target.value })}
                  required
                />
              </label>
              <label>
                Teléfono
                <input
                  type="text"
                  value={newCustomer.telefono}
                  onChange={e => setNewCustomer({ ...newCustomer, telefono: e.target.value })}
                />
              </label>
            </div>
            <footer>
              <button type="button" className="secondary" onClick={() => setShowCustomerModal(false)}>Cancelar</button>
              <button type="submit">Guardar Cliente</button>
            </footer>
          </form>
        </article>
      </dialog>

      {/* Left Column: POS Interface */}
      <div>
        <hgroup>
          <p>Agrega productos al carrito para iniciar una venta</p>
        </hgroup>

        {/* Product Search */}
        <div style={{ position: 'relative', marginBottom: '1rem' }}>
          <Search
            size={18}
            style={{
              position: 'absolute',
              top: '50%',
              left: '15px',
              transform: 'translateY(-50%)',
              pointerEvents: 'none',
              color: 'var(--pico-muted-color)',
              zIndex: 1
            }}
          />
          <input
            type="text"
            placeholder="Buscar por nombre o SKU..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            style={{ paddingLeft: '45px', marginBottom: 0 }}
          />

          {products.length > 0 && (
            <div style={{
              position: 'absolute',
              top: '100%',
              left: 0,
              right: 0,
              zIndex: 100,
              backgroundColor: 'var(--pico-background-color)',
              border: '1px solid var(--pico-muted-border-color)',
              borderRadius: 'var(--pico-border-radius)',
              boxShadow: 'var(--pico-box-shadow)'
            }}>
              {products.map(p => (
                <div
                  key={p.id}
                  onClick={() => addToCart(p)}
                  style={{
                    padding: '10px 15px',
                    cursor: 'pointer',
                    display: 'flex',
                    justifyContent: 'space-between',
                    borderBottom: '1px solid var(--pico-muted-border-color)'
                  }}
                >
                  <span
                    onClick={(e) => {
                      e.stopPropagation();
                      setSelectedProductDetails(p);
                    }}
                    style={{ cursor: 'pointer', textDecoration: 'underline' }}
                  >
                    {p.nombre} <small>({p.sku})</small>
                  </span>
                  <strong>${p.precio_venta}</strong>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Cart Table */}
        <figure>
          <table>
            <thead>
              <tr>
                <th>Producto</th>
                <th>Precio</th>
                <th>Cantidad</th>
                <th>Subtotal</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {cart.map(item => (
                <tr key={item.id}>
                  <td>
                    <a
                      href="#"
                      onClick={(e) => { e.preventDefault(); setSelectedProductDetails(item); }}
                      style={{ textDecoration: 'none', color: 'inherit', fontWeight: 500 }}
                    >
                      {item.nombre}
                    </a>
                  </td>
                  <td>${item.precio_venta}</td>
                  <td style={{ width: '150px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                      <button className="outline" onClick={() => updateQuantity(item.id, -1)} style={{ padding: '2px 5px' }}><Minus size={14} /></button>
                      <span>{item.quantity}</span>
                      <button className="outline" onClick={() => updateQuantity(item.id, 1)} style={{ padding: '2px 5px' }}><Plus size={14} /></button>
                    </div>
                  </td>
                  <td>${(item.precio_venta * item.quantity).toLocaleString()}</td>
                  <td>
                    <button className="outline secondary" onClick={() => removeFromCart(item.id)} style={{ padding: '2px 5px' }}><Trash2 size={14} /></button>
                  </td>
                </tr>
              ))}
              {cart.length === 0 && (
                <tr>
                  <td colSpan={5} style={{ textAlign: 'center', padding: '2rem' }}>El carrito está vacío</td>
                </tr>
              )}
            </tbody>
          </table>
        </figure>
      </div>

      {/* Right Column: Checkout Summary */}
      <aside>
        <article>
          <header>Resumen de Venta</header>

          {/* Customer Selection */}
          <div style={{ marginBottom: '1rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: '5px' }}>
              <label style={{ marginBottom: 0 }}>Cliente (Identificación)</label>
              <button
                className="outline"
                style={{ padding: '3px 8px', fontSize: '0.8rem', border: 'none' }}
                onClick={() => {
                  setNewCustomer({ ...newCustomer, identificacion: customerSearch });
                  setShowCustomerModal(true);
                }}
              >
                + Nuevo
              </button>
            </div>
            <div style={{ position: 'relative' }}>
              <Search
                size={18}
                style={{
                  position: 'absolute',
                  top: '50%',
                  left: '15px',
                  transform: 'translateY(-50%)',
                  pointerEvents: 'none',
                  color: 'var(--pico-muted-color)',
                  zIndex: 1
                }}
              />
              <input
                type="text"
                placeholder="Nro Identificación o Nombre..."
                value={selectedCustomer ? `${selectedCustomer.nombre} (${selectedCustomer.identificacion})` : customerSearch}
                onChange={(e) => {
                  setCustomerSearch(e.target.value);
                  setSelectedCustomer(null);
                }}
                style={{ paddingLeft: '45px' }}
              />
              {customers.length > 0 && !selectedCustomer && (
                <div style={{
                  position: 'absolute',
                  top: '100%',
                  left: 0,
                  right: 0,
                  zIndex: 100,
                  backgroundColor: 'var(--pico-card-bg)',
                  border: '1px solid var(--pico-muted-border-color)',
                  boxShadow: 'var(--pico-box-shadow)'
                }}>
                  {customers.map(c => (
                    <div
                      key={c.id}
                      onClick={() => {
                        setSelectedCustomer(c);
                        setCustomerSearch('');
                        setCustomers([]);
                      }}
                      style={{ padding: '8px 10px', cursor: 'pointer', borderBottom: '1px solid var(--pico-muted-border-color)' }}
                    >
                      <strong>{c.identificacion}</strong> - {c.nombre}
                    </div>
                  ))}
                </div>
              )}
            </div>
            {!selectedCustomer && (
              <small style={{ color: 'var(--pico-secondary)' }}>Venta al público general if non selected</small>
            )}
          </div>

          <hr />

          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
            <span>Subtotal</span>
            <span>${cartTotal.toLocaleString()}</span>
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 'bold', fontSize: '1.2rem', marginBottom: '1.5rem' }}>
            <span>Total</span>
            <span>${cartTotal.toLocaleString()}</span>
          </div>

          <div style={{ marginBottom: '1rem' }}>
            <label>Método de Pago</label>
            <div style={{ display: 'flex', gap: '10px' }}>
              <button className="secondary" style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '10px' }}>
                <Banknote size={24} />
                <span>Efectivo</span>
              </button>
              <button className="outline" disabled style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '10px' }}>
                <CreditCard size={24} />
                <span>Tarjeta</span>
              </button>
            </div>
          </div>

          <footer>
            <button
              full-width
              disabled={cart.length === 0 || isProcessing}
              onClick={handleCheckout}
              aria-busy={isProcessing}
            >
              Finalizar Venta
            </button>
          </footer>
        </article>
      </aside>

      <ProductDetailsModal
        isOpen={!!selectedProductDetails}
        onClose={() => setSelectedProductDetails(null)}
        product={selectedProductDetails}
      />
    </div>
  );
}
