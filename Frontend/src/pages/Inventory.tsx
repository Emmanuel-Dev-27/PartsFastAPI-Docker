import { useEffect, useState } from 'react';
import client from '../api/client';
import EditProductModal from '../components/EditProductModal';

interface Product {
  id: number;
  sku: string;
  nombre: string;
  marca: { id: number; nombre: string };
  categoria: { id: number; nombre: string };
  id_marca?: number;
  id_categoria?: number;
  precio_venta: number;
  stock_minimo: number;
  codigo_fabricante: string;
  stock_actual: number; // Nueva propiedad
}

export default function Inventory() {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [editingProduct, setEditingProduct] = useState<Product | null>(null);
  useEffect(() => {
    loadProducts();
  }, []);

  const loadProducts = async () => {
    try {
      const response = await client.get('/productos/');
      if (response.data.items) {
        setProducts(response.data.items);
      } else if (Array.isArray(response.data)) {
        setProducts(response.data);
      } else {
        setProducts([]);
      }
    } catch (error) {
      console.error('Error fetching products:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async (updatedProduct: any) => {
    try {
      await client.put(`/productos/${updatedProduct.id}`, updatedProduct);
      setEditingProduct(null);
      await loadProducts();
    } catch (error) {
      console.error('Error updating product:', error);
      alert('Failed to update product');
    }
  };

  const filteredProducts = products.filter(p =>
    p.nombre.toLowerCase().includes(searchTerm.toLowerCase()) ||
    p.sku.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <article>
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h3>Inventario de Productos</h3>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <input
            type="search"
            placeholder="Buscar productos..."
            style={{ marginBottom: 0, width: '300px' }}
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
      </header>

      {loading ? (
        <div aria-busy="true">Cargando inventario...</div>
      ) : (
        <div style={{ overflowX: 'auto' }}>
          <table className="striped">
            <thead>
              <tr>
                <th scope="col">SKU</th>
                <th scope="col">Producto</th>
                <th scope="col">Categoría</th>
                <th scope="col">Stock</th>
                <th scope="col">Precio</th>
                <th scope="col">Acciones</th>
              </tr>
            </thead>
            <tbody>
              {filteredProducts.map(product => (
                <tr key={product.id}>
                  <td><strong>{product.sku}</strong></td>
                  <td>{product.nombre}</td>
                  <td>{product.categoria?.nombre || 'General'}</td>
                  <td>
                    <span style={{
                      color: (product.stock_actual <= product.stock_minimo) ? 'var(--pico-del-color)' : 'inherit',
                      fontWeight: (product.stock_actual <= product.stock_minimo) ? 'bold' : 'normal'
                    }}>
                      {product.stock_actual}
                    </span>
                  </td>
                  <td>${product.precio_venta.toFixed(2)}</td>
                  <td>
                    <button
                      className="outline contrast"
                      style={{ padding: '0.2rem 0.5rem', fontSize: '0.8rem' }}
                      onClick={() => setEditingProduct(product)}
                    >
                      Editar
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {filteredProducts.length === 0 && !loading && (
        <p style={{ textAlign: 'center', padding: '2rem' }}>No products found matching your search.</p>
      )}
      <EditProductModal
        isOpen={!!editingProduct}
        onClose={() => setEditingProduct(null)}
        product={editingProduct}
        onSave={handleSave}
      />
    </article>
  );
}
