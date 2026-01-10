import { useState, useEffect } from 'react';
import client from '../api/client';

interface AddProductModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: (product: any) => void;
}

export default function AddProductModal({ isOpen, onClose, onSuccess }: AddProductModalProps) {
  const [formData, setFormData] = useState({
    sku: '',
    codigo_fabricante: '',
    nombre: '',
    es_universal: false,
    precio_venta: 0,
    stock_minimo: 5,
    id_marca: '',
    id_categoria: ''
  });

  const [marcas, setMarcas] = useState<any[]>([]);
  const [categorias, setCategorias] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (isOpen) {
      fetchExtras();
    }
  }, [isOpen]);

  const fetchExtras = async () => {
    try {
      const [m, c] = await Promise.all([
        client.get('/productos/marcas'),
        client.get('/productos/categorias')
      ]);
      setMarcas(m.data);
      setCategorias(c.data);
    } catch (e) { console.error(e); }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.id_marca || !formData.id_categoria) {
      alert('Debe seleccionar Marca y Categoría');
      return;
    }
    setLoading(true);
    try {
      const resp = await client.post('/productos/', {
        ...formData,
        id_marca: Number(formData.id_marca),
        id_categoria: Number(formData.id_categoria),
        precio_venta: Number(formData.precio_venta),
        stock_minimo: Number(formData.stock_minimo)
      });
      onSuccess(resp.data);
      onClose();
    } catch (error) {
      console.error('Error creating product:', error);
      alert('Error al crear producto. Verifique que el SKU sea único.');
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <dialog open>
      <article style={{ width: '700px', maxWidth: '95vw' }}>
        <header>
          <a href="#close" aria-label="Close" className="close" onClick={onClose}></a>
          <strong>Nuevo Producto / Repuesto</strong>
        </header>
        <form onSubmit={handleSubmit}>
          <div className="grid">
            <label>
              SKU (Código Interno)
              <input type="text" required value={formData.sku} onChange={e => setFormData({ ...formData, sku: e.target.value })} />
            </label>
            <label>
              Código de Fabricante
              <input type="text" required value={formData.codigo_fabricante} onChange={e => setFormData({ ...formData, codigo_fabricante: e.target.value })} />
            </label>
          </div>

          <label>
            Nombre del Producto
            <input type="text" required value={formData.nombre} onChange={e => setFormData({ ...formData, nombre: e.target.value })} />
          </label>

          <div className="grid">
            <div>
              <label>Marca</label>
              <div style={{ display: 'flex', gap: '5px' }}>
                <select required value={formData.id_marca} onChange={e => setFormData({ ...formData, id_marca: e.target.value })} style={{ marginBottom: 0 }}>
                  <option value="">Seleccione...</option>
                  {marcas.map(m => <option key={m.id} value={m.id}>{m.nombre}</option>)}
                </select>
                <button
                  type="button"
                  className="outline"
                  onClick={async () => {
                    const name = prompt("Nombre de la nueva marca:");
                    if (name) {
                      try {
                        const resp = await client.post('/productos/marcas', { nombre: name });
                        setMarcas([...marcas, resp.data]);
                        setFormData({ ...formData, id_marca: String(resp.data.id) });
                      } catch (e) { alert('Error al crear marca'); }
                    }
                  }}
                  style={{ marginBottom: 0, padding: '5px 15px' }}
                >
                  +
                </button>
              </div>
            </div>
            <div>
              <label>Categoría</label>
              <div style={{ display: 'flex', gap: '5px' }}>
                <select required value={formData.id_categoria} onChange={e => setFormData({ ...formData, id_categoria: e.target.value })} style={{ marginBottom: 0 }}>
                  <option value="">Seleccione...</option>
                  {categorias.map(c => <option key={c.id} value={c.id}>{c.nombre}</option>)}
                </select>
                <button
                  type="button"
                  className="outline"
                  onClick={async () => {
                    const name = prompt("Nombre de la nueva categoría:");
                    if (name) {
                      try {
                        const resp = await client.post('/productos/categorias', { nombre: name });
                        setCategorias([...categorias, resp.data]);
                        setFormData({ ...formData, id_categoria: String(resp.data.id) });
                      } catch (e) { alert('Error al crear categoría'); }
                    }
                  }}
                  style={{ marginBottom: 0, padding: '5px 15px' }}
                >
                  +
                </button>
              </div>
            </div>
          </div>

          <div className="grid">
            <label>
              Precio Sugerido de Venta
              <input type="number" step="0.01" required value={formData.precio_venta} onChange={e => setFormData({ ...formData, precio_venta: Number(e.target.value) })} />
            </label>
            <label>
              Stock Mínimo (Alerta)
              <input type="number" required value={formData.stock_minimo} onChange={e => setFormData({ ...formData, stock_minimo: Number(e.target.value) })} />
            </label>
            <label style={{ display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
              <input type="checkbox" checked={formData.es_universal} onChange={e => setFormData({ ...formData, es_universal: e.target.checked })} />
              Repuesto Universal
            </label>
          </div>

          <footer>
            <button type="button" className="secondary" onClick={onClose} disabled={loading}>Cancelar</button>
            <button type="submit" aria-busy={loading}>Catalogar Producto</button>
          </footer>
        </form>
      </article>
    </dialog>
  );
}
