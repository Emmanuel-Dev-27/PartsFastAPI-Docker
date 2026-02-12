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

        <div style={{ display: 'grid', gap: '1.5rem' }}>
          <section>
            <hgroup style={{ marginBottom: '1rem' }}>
              <h2 style={{ fontSize: '1.4rem', color: 'var(--pico-contrast)' }}>{product.nombre}</h2>
              <p style={{ color: 'var(--pico-muted-color)' }}>SKU: {product.sku}</p>
            </hgroup>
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

        <footer>
          <button className="secondary" onClick={onClose}>Cerrar</button>
        </footer>
      </article>
    </dialog>
  );
}
