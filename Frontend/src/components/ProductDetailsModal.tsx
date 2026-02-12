import { Package, Tag, Hash, DollarSign, Archive, Factory } from 'lucide-react';

interface ProductDetailsModalProps {
  isOpen: boolean;
  onClose: () => void;
  product: any;
}

export default function ProductDetailsModal({ isOpen, onClose, product }: ProductDetailsModalProps) {
  if (!product) return null;

  return (
    <dialog open={isOpen}>
      <article style={{ maxWidth: '600px', width: '90vw' }}>
        <header>
          <button aria-label="Close" rel="prev" onClick={onClose} type="button"></button>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <Package size={24} color="var(--pico-primary)" />
            <h4 style={{ margin: 0 }}>Detalles del Producto</h4>
          </div>
        </header>

        <div style={{ display: 'grid', gap: '1.5rem', gridTemplateColumns: product.imagen_url ? '250px 1fr' : '1fr' }}>
          {product.imagen_url && (
            <div style={{ textAlign: 'center' }}>
              <img
                src={product.imagen_url.startsWith('http') ? product.imagen_url : `${import.meta.env.VITE_API_BASE_URL || ''}${product.imagen_url}`}
                alt={product.nombre}
                style={{ borderRadius: '8px', width: '100%', height: 'auto', border: '1px solid var(--pico-muted-border-color)' }}
              />
            </div>
          )}

          <div style={{ display: 'grid', gap: '1rem' }}>
            <section>
              <hgroup style={{ marginBottom: '1rem' }}>
                <h2 style={{ fontSize: '1.4rem', color: 'var(--pico-contrast)', margin: 0 }}>{product.nombre}</h2>
                <p style={{ color: 'var(--pico-muted-color)' }}>SKU: {product.sku}</p>
              </hgroup>

              {product.descripcion && (
                <div style={{ marginBottom: '1rem', backgroundColor: 'var(--pico-card-background-color)', padding: '1rem', borderRadius: '8px' }}>
                  <small style={{ display: 'block', color: 'var(--pico-muted-color)', marginBottom: '0.5rem', fontWeight: 'bold' }}>DESCRIPCIÓN</small>
                  <p style={{ margin: 0, fontSize: '0.95rem' }}>{product.descripcion}</p>
                </div>
              )}
            </section>

            <div className="grid">
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                  <Factory size={16} color="var(--pico-muted-color)" />
                  <span style={{ fontWeight: 600, fontSize: '0.85rem' }}>Marca</span>
                </div>
                <p style={{ margin: 0 }}>{product.marca?.nombre || 'General'}</p>
              </div>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                  <Tag size={16} color="var(--pico-muted-color)" />
                  <span style={{ fontWeight: 600, fontSize: '0.85rem' }}>Categoría</span>
                </div>
                <p style={{ margin: 0 }}>{product.categoria?.nombre || 'Sin categoría'}</p>
              </div>
            </div>

            <div className="grid">
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                  <DollarSign size={16} color="var(--pico-muted-color)" />
                  <span style={{ fontWeight: 600, fontSize: '0.85rem' }}>Precio de Venta</span>
                </div>
                <p style={{ margin: 0, fontSize: '1.2rem', fontWeight: 600, color: 'var(--pico-primary)' }}>
                  ${product.precio_venta?.toLocaleString()}
                </p>
              </div>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                  <Archive size={16} color="var(--pico-muted-color)" />
                  <span style={{ fontWeight: 600, fontSize: '0.85rem' }}>Stock Actual</span>
                </div>
                <p style={{ margin: 0, color: (product.inventario?.cantidad_actual || 0) <= (product.stock_minimo || 0) ? 'var(--pico-del-color)' : 'inherit' }}>
                  {product.inventario?.cantidad_actual || 0} unidades
                </p>
              </div>
            </div>

            <div className="grid">
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                  <Hash size={16} color="var(--pico-muted-color)" />
                  <span style={{ fontWeight: 600, fontSize: '0.85rem' }}>Código Fabricante</span>
                </div>
                <p style={{ margin: 0 }}>{product.codigo_fabricante || 'N/A'}</p>
              </div>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                  <Hash size={16} color="var(--pico-muted-color)" />
                  <span style={{ fontWeight: 600, fontSize: '0.85rem' }}>Stock Mínimo</span>
                </div>
                <p style={{ margin: 0 }}>{product.stock_minimo} unidades</p>
              </div>
            </div>
          </div>
        </div>

        <footer>
          <button className="secondary" onClick={onClose}>Cerrar</button>
        </footer>
      </article>
    </dialog>
  );
}
