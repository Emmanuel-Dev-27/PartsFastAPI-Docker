import { useState, useEffect, useMemo } from 'react';
import { Search, ShoppingCart, Plus, Minus, Trash2, CreditCard, Banknote } from 'lucide-react';
import client from '../api/client';

interface Product {
  id: number;
  sku: string;
  nombre: string;
  precio_venta: number;
  stock_actual?: number;
}

interface Customer {
  id: number;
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
      if (customerSearch.length > 2) {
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
      {/* Left Column: POS Interface */}
      <div>
        <hgroup>
          <h3>Punto de Venta</h3>
          <p>Agrega productos al carrito para iniciar una venta</p>
        </hgroup>

        {/* Product Search */}
        <div style={{ position: 'relative', marginBottom: '1rem' }}>
          <label>
            <Search size={18} style={{ position: 'absolute', top: '45px', left: '15px' }} />
            <input
              type="search"
              placeholder="Buscar por nombre o SKU..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{ paddingLeft: '45px' }}
            />
          </label>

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
                  <span>{p.nombre} <small>({p.sku})</small></span>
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
                  <td>{item.nombre}</td>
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
            <label>
              Cliente
              <div style={{ position: 'relative' }}>
                <input
                  type="text"
                  placeholder="Buscar cliente..."
                  value={selectedCustomer ? selectedCustomer.nombre : customerSearch}
                  onChange={(e) => {
                    setCustomerSearch(e.target.value);
                    setSelectedCustomer(null);
                  }}
                />
                {customers.length > 0 && !selectedCustomer && (
                  <div style={{
                    position: 'absolute',
                    top: '100%',
                    left: 0,
                    right: 0,
                    zIndex: 100,
                    backgroundColor: 'var(--pico-card-background-color)',
                    border: '1px solid var(--pico-muted-border-color)'
                  }}>
                    {customers.map(c => (
                      <div
                        key={c.id}
                        onClick={() => {
                          setSelectedCustomer(c);
                          setCustomerSearch('');
                          setCustomers([]);
                        }}
                        style={{ padding: '5px 10px', cursor: 'pointer' }}
                      >
                        {c.nombre}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </label>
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
    </div>
  );
}
