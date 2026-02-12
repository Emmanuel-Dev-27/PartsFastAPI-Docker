import { useEffect, useState } from 'react';
import client from '../api/client';
import EditProductModal from '../components/EditProductModal';
import ProductDetailsModal from '../components/ProductDetailsModal';
import { Package, Image as ImageIcon } from 'lucide-react';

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
  stock_actual: number;
  imagen_url?: string;
  descripcion?: string;
}

export default function Inventory() {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [editingProduct, setEditingProduct] = useState<Product | null>(null);
  const [selectedProductDetails, setSelectedProductDetails] = useState<Product | null>(null);
  const [brands, setBrands] = useState<{ id: number; nombre: string }[]>([]);
  const [categories, setCategories] = useState<{ id: number; nombre: string }[]>([]);
  const [selectedBrand, setSelectedBrand] = useState<number | ''>('');
  const [selectedCategory, setSelectedCategory] = useState<number | ''>('');

  // Estados de paginación
  const [offset, setOffset] = useState(0);
  const [total, setTotal] = useState(0);
  const limit = 20;

  useEffect(() => {
    fetchFilters();
  }, []);

  const fetchFilters = async () => {
    try {
      const [brandsRes, categoriesRes] = await Promise.all([
        client.get('/productos/marcas'),
        client.get('/productos/categorias')
      ]);
      setBrands(brandsRes.data);
      setCategories(categoriesRes.data);
    } catch (e) { console.error('Error fetching filters:', e); }
  };

  useEffect(() => {
    const delayDebounceFn = setTimeout(() => {
      loadProducts(0, searchTerm, selectedBrand, selectedCategory);
      setOffset(0);
    }, 500);

    return () => clearTimeout(delayDebounceFn);
  }, [searchTerm, selectedBrand, selectedCategory]);

  const loadProducts = async (
    currentOffset: number = offset,
    query: string = searchTerm,
    brandId: number | '' = selectedBrand,
    catId: number | '' = selectedCategory
  ) => {
    setLoading(true);
    try {
      const response = await client.get('/productos/', {
        params: {
          q: query,
          id_marca: brandId || undefined,
          id_categoria: catId || undefined,
          offset: currentOffset,
          limit: limit
        }
      });
      if (response.data.items) {
        setProducts(response.data.items);
        setTotal(response.data.total);
      } else if (Array.isArray(response.data)) {
        setProducts(response.data);
        setTotal(response.data.length);
      }
    } catch (error) {
      console.error('Error fetching products:', error);
    } finally {
      setLoading(false);
    }
  };

  const handlePageChange = (newOffset: number) => {
    setOffset(newOffset);
    loadProducts(newOffset, searchTerm);
  };

  const handleSave = async (updatedProduct: any) => {
    try {
      await client.put(`/productos/${updatedProduct.id}`, updatedProduct);
      setEditingProduct(null);
      await loadProducts(offset); // Cargar la página actual
    } catch (error) {
      console.error('Error updating product:', error);
      alert('Failed to update product');
    }
  };

  return (
    <article>
      <header style={{ display: 'flex', justifyContent: 'flex-end', alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <Package size={20} color="var(--pico-muted-color)" />
          <select
            value={selectedBrand}
            onChange={(e) => setSelectedBrand(e.target.value ? Number(e.target.value) : '')}
            style={{ marginBottom: 0, width: '180px' }}
          >
            <option value="">Todas las Marcas</option>
            {brands.map(b => <option key={b.id} value={b.id}>{b.nombre}</option>)}
          </select>
          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value ? Number(e.target.value) : '')}
            style={{ marginBottom: 0, width: '180px' }}
          >
            <option value="">Todas las Categorías</option>
            {categories.map(c => <option key={c.id} value={c.id}>{c.nombre}</option>)}
          </select>
          <input
            type="search"
            placeholder="Buscar productos..."
            style={{ marginBottom: 0, width: '250px' }}
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>
      </header>

      {loading ? (
        <div aria-busy="true">Cargando inventario...</div>
      ) : (
        <>
          <div style={{ overflowX: 'auto' }}>
            <table className="striped">
              <thead>
                <tr>
                  <th scope="col">Imagen</th>
                  <th scope="col">SKU</th>
                  <th scope="col">Producto</th>
                  <th scope="col">Marca</th>
                  <th scope="col">Categoría</th>
                  <th scope="col">Stock</th>
                  <th scope="col">Precio</th>
                  <th scope="col">Acciones</th>
                </tr>
              </thead>
              <tbody>
                {products.map(product => (
                  <tr key={product.id}>
                    <td>
                      <div style={{ width: '40px', height: '40px', display: 'flex', alignItems: 'center', justifyContent: 'center', backgroundColor: 'var(--pico-card-background-color)', borderRadius: '4px', overflow: 'hidden' }}>
                        {product.imagen_url ? (
                          <img
                            src={product.imagen_url.startsWith('http') ? product.imagen_url : `${import.meta.env.VITE_API_BASE_URL || ''}${product.imagen_url}`}
                            alt={product.nombre}
                            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                          />
                        ) : (
                          <ImageIcon size={20} color="var(--pico-muted-color)" />
                        )}
                      </div>
                    </td>
                    <td><strong>{product.sku}</strong></td>
                    <td>
                      <a
                        href="#"
                        onClick={(e) => { e.preventDefault(); setSelectedProductDetails(product); }}
                        style={{ textDecoration: 'none', color: 'inherit', fontWeight: 500 }}
                      >
                        {product.nombre}
                      </a>
                    </td>
                    <td>{product.marca?.nombre || 'N/A'}</td>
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

          {/* Paginación */}
          <footer style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '20px' }}>
            <small>
              Mostrando {total === 0 ? 0 : offset + 1} - {Math.min(offset + limit, total)} de {total} productos
            </small>
            <div style={{ display: 'flex', gap: '10px' }}>
              <button
                className="outline"
                style={{ padding: '5px 15px', marginBottom: 0 }}
                disabled={offset === 0}
                onClick={() => handlePageChange(Math.max(0, offset - limit))}
              >
                Anterior
              </button>
              <button
                className="outline"
                style={{ padding: '5px 15px', marginBottom: 0 }}
                disabled={offset + limit >= total}
                onClick={() => handlePageChange(offset + limit)}
              >
                Siguiente
              </button>
            </div>
          </footer>
        </>
      )}

      {products.length === 0 && !loading && (
        <p style={{ textAlign: 'center', padding: '2rem' }}>No se encontraron productos coincidentes.</p>
      )}
      <ProductDetailsModal
        isOpen={!!selectedProductDetails}
        onClose={() => setSelectedProductDetails(null)}
        product={selectedProductDetails}
      />
      <EditProductModal
        isOpen={!!editingProduct}
        onClose={() => setEditingProduct(null)}
        product={editingProduct}
        onSave={handleSave}
      />
    </article>
  );
}
