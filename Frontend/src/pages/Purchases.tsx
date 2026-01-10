import { useState, useEffect, useMemo } from 'react';
import { Search, ShoppingBasket, Trash2, Package, Truck, UserPlus, PlusCircle } from 'lucide-react';
import client from '../api/client';
import AddSupplierModal from '../components/AddSupplierModal';
import AddProductModal from '../components/AddProductModal';

interface Product {
  id: number;
  sku: string;
  nombre: string;
  precio_venta: number;
}

interface Supplier {
  id: number;
  nombre: string;
}

interface PurchaseItem extends Product {
  quantity: number;
  cost: number;
  newSalePrice: number;
}

export default function Purchases() {
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [selectedSupplierId, setSelectedSupplierId] = useState<number | ''>('');
  const [searchTerm, setSearchTerm] = useState('');
  const [products, setProducts] = useState<Product[]>([]);
  const [items, setItems] = useState<PurchaseItem[]>([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [success, setSuccess] = useState(false);

  // Modal states
  const [isSupplierModalOpen, setIsSupplierModalOpen] = useState(false);
  const [isProductModalOpen, setIsProductModalOpen] = useState(false);

  useEffect(() => {
    fetchSuppliers();
  }, []);

  useEffect(() => {
    const delayDebounceFn = setTimeout(() => {
      if (searchTerm.length > 2) fetchProducts();
      else setProducts([]);
    }, 300);
    return () => clearTimeout(delayDebounceFn);
  }, [searchTerm]);

  const fetchSuppliers = async () => {
    try {
      const resp = await client.get('/proveedores');
      setSuppliers(resp.data);
    } catch (e) { console.error(e); }
  };

  const fetchProducts = async () => {
    try {
      const resp = await client.get(`/productos/?q=${searchTerm}&limit=10`);
      setProducts(resp.data.items);
    } catch (e) { console.error(e); }
  };

  const addItem = (product: Product) => {
    if (items.find(i => i.id === product.id)) return;
    setItems([...items, { ...product, quantity: 1, cost: 0, newSalePrice: product.precio_venta }]);
    setSearchTerm('');
    setProducts([]);
  };

  const removeItem = (id: number) => {
    setItems(items.filter(i => i.id !== id));
  };

  const updateItem = (id: number, field: keyof PurchaseItem, value: number) => {
    setItems(items.map(i => i.id === id ? { ...i, [field]: value } : i));
  };

  const handleSupplierAdded = (newSupplier: Supplier) => {
    setSuppliers([...suppliers, newSupplier]);
    setSelectedSupplierId(newSupplier.id);
  };

  const handleProductAdded = (newProduct: Product) => {
    addItem(newProduct);
  };

  const total = useMemo(() => items.reduce((sum, i) => sum + (i.cost * i.quantity), 0), [items]);

  const handleProcessPurchase = async () => {
    if (!selectedSupplierId || items.length === 0) return;
    setIsProcessing(true);
    try {
      // 1. Crear Orden de Compra
      const orderPayload = {
        id_proveedor: selectedSupplierId,
        fecha_esperada_entrega: new Date().toISOString().split('T')[0],
        detalles: items.map(i => ({
          id_producto: i.id,
          cantidad_pedida: i.quantity,
          precio_unitario: i.cost
        }))
      };

      const orderResp = await client.post('/ordenes-compra', orderPayload);
      const orderId = orderResp.data.id;

      // 2. Registrar Recepción inmediatamente (flujo simplificado solicitado)
      // Necesitamos los IDs de los detalles creados. 
      // El backend actual retorna la orden, pero para la recepción necesitamos los IDs de DetalleOrdenCompra.
      // Vamos a obtener los detalles primero.
      const detailsResp = await client.get(`/ordenes-compra/${orderId}/detalles`);
      const details = detailsResp.data; // Lista de {id_detalle, id_producto, ...}

      const receiptPayload = {
        detalles_recepcion: {} as Record<number, any>
      };

      details.forEach((d: any) => {
        const item = items.find(i => i.id === d.id_producto);
        if (item) {
          receiptPayload.detalles_recepcion[d.id_detalle] = {
            cantidad_recibida: item.quantity,
            nuevo_precio_venta: item.newSalePrice
          };
        }
      });

      await client.post(`/ordenes-compra/${orderId}/recepcion`, receiptPayload);

      setSuccess(true);
      setItems([]);
      setSelectedSupplierId('');
    } catch (e) {
      console.error(e);
      alert('Error al procesar la compra. Verifique los datos.');
    } finally {
      setIsProcessing(false);
    }
  };

  if (success) {
    return (
      <article className="text-center" style={{ padding: '3rem' }}>
        <header>
          <div style={{ color: 'var(--pico-ins-color)', marginBottom: '1rem' }}>
            <ShoppingBasket size={64} />
          </div>
          <h2>¡Compra Procesada con Éxito!</h2>
          <p>El inventario ha sido actualizado y los precios de venta ajustados.</p>
        </header>
        <button onClick={() => setSuccess(false)}>Nueva Compra</button>
      </article>
    );
  }

  return (
    <div className="grid" style={{ gridTemplateColumns: '1fr 400px', gap: '2rem' }}>
      <div>
        <hgroup>
          <h3>Gestión de Suministros</h3>
          <p>Registra entradas de mercadería y ajusta precios de venta</p>
        </hgroup>

        <article>
          <div className="grid">
            <div>
              <label>Proveedor</label>
              <div style={{ display: 'flex', gap: '10px' }}>
                <select
                  value={selectedSupplierId}
                  onChange={e => setSelectedSupplierId(Number(e.target.value))}
                  style={{ marginBottom: 0 }}
                  required
                >
                  <option value="">Seleccione...</option>
                  {suppliers.map(s => <option key={s.id} value={s.id}>{s.nombre}</option>)}
                </select>
                <button
                  className="outline"
                  onClick={() => setIsSupplierModalOpen(true)}
                  style={{ marginBottom: 0, padding: '5px 15px' }}
                  title="Nuevo Proveedor"
                >
                  <UserPlus size={18} />
                </button>
              </div>
            </div>

            <div style={{ position: 'relative' }}>
              <label>Añadir Producto</label>
              <div style={{ display: 'flex', gap: '10px' }}>
                <div style={{ position: 'relative', flex: 1 }}>
                  <Search size={16} style={{ position: 'absolute', top: '12px', left: '12px', color: 'var(--pico-muted-color)' }} />
                  <input
                    type="text"
                    placeholder="Buscar SKU o nombre..."
                    value={searchTerm}
                    onChange={e => setSearchTerm(e.target.value)}
                    style={{ paddingLeft: '35px', marginBottom: 0 }}
                  />
                  {products.length > 0 && (
                    <div style={{
                      position: 'absolute', top: '100%', left: 0, right: 0, zIndex: 10,
                      backgroundColor: 'var(--pico-background-color)', border: '1px solid var(--pico-muted-border-color)',
                      borderRadius: 'var(--pico-border-radius)', boxShadow: 'var(--pico-box-shadow)'
                    }}>
                      {products.map(p => (
                        <div key={p.id} onClick={() => addItem(p)} style={{ padding: '10px', cursor: 'pointer', borderBottom: '1px solid var(--pico-muted-border-color)' }}>
                          <strong>{p.sku}</strong> - {p.nombre}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
                <button
                  className="outline"
                  onClick={() => setIsProductModalOpen(true)}
                  style={{ marginBottom: 0, padding: '5px 15px' }}
                  title="Nuevo Producto"
                >
                  <PlusCircle size={18} />
                </button>
              </div>
            </div>
          </div>
        </article>

        <figure>
          <table>
            <thead>
              <tr>
                <th>Producto</th>
                <th style={{ width: '100px' }}>Cant.</th>
                <th style={{ width: '120px' }}>Costo U.</th>
                <th style={{ width: '120px' }}>P. Venta</th>
                <th style={{ width: '120px' }}>Subtotal</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {items.map(item => (
                <tr key={item.id}>
                  <td>
                    <small>{item.sku}</small><br />
                    <strong>{item.nombre}</strong>
                  </td>
                  <td>
                    <input type="number" min="1" value={item.quantity} onChange={e => updateItem(item.id, 'quantity', Number(e.target.value))} style={{ marginBottom: 0 }} />
                  </td>
                  <td>
                    <input type="number" step="0.01" value={item.cost} onChange={e => updateItem(item.id, 'cost', Number(e.target.value))} style={{ marginBottom: 0 }} />
                  </td>
                  <td>
                    <input type="number" step="0.01" value={item.newSalePrice} onChange={e => updateItem(item.id, 'newSalePrice', Number(e.target.value))} style={{ marginBottom: 0 }} />
                  </td>
                  <td>${(item.quantity * item.cost).toLocaleString()}</td>
                  <td>
                    <button className="outline secondary" onClick={() => removeItem(item.id)} style={{ padding: '5px' }}>
                      <Trash2 size={16} />
                    </button>
                  </td>
                </tr>
              ))}
              {items.length === 0 && (
                <tr>
                  <td colSpan={6} style={{ textAlign: 'center', padding: '3rem' }}>
                    <Package size={48} style={{ opacity: 0.2, marginBottom: '1rem' }} /><br />
                    No hay productos en la lista de compra
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </figure>
      </div>

      <aside>
        <article>
          <header>
            <Truck size={20} style={{ marginRight: '10px' }} />
            Resumen de Compra
          </header>

          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
            <span>Items:</span>
            <strong>{items.length}</strong>
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '1.5rem', marginBottom: '2rem' }}>
            <span>Total:</span>
            <strong>${total.toLocaleString()}</strong>
          </div>

          <footer>
            <button
              className="contrast"
              full-width
              disabled={items.length === 0 || !selectedSupplierId || isProcessing}
              onClick={handleProcessPurchase}
              aria-busy={isProcessing}
            >
              Procesar Entrada
            </button>
          </footer>
        </article>

        <div style={{ marginTop: '1rem' }}>
          <small style={{ color: 'var(--pico-muted-color)' }}>
            * Al procesar la entrada, el stock aumentará automáticamente y los precios de venta se actualizarán si fueron modificados.
          </small>
        </div>
      </aside>

      <AddSupplierModal
        isOpen={isSupplierModalOpen}
        onClose={() => setIsSupplierModalOpen(false)}
        onSuccess={handleSupplierAdded}
      />

      <AddProductModal
        isOpen={isProductModalOpen}
        onClose={() => setIsProductModalOpen(false)}
        onSuccess={handleProductAdded}
      />
    </div>
  );
}
