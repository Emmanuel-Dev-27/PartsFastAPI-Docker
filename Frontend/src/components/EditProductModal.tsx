import { useState, useEffect } from 'react';
import client from '../api/client';

interface EditProductModalProps {
  isOpen: boolean;
  onClose: () => void;
  product: any;
  onSave: (updatedProduct: any) => Promise<void>;
}

interface Marca {
  id: number;
  nombre: string;
}

interface Categoria {
  id: number;
  nombre: string;
}

export default function EditProductModal({ isOpen, onClose, product, onSave }: EditProductModalProps) {
  const [formData, setFormData] = useState({
    sku: '',
    nombre: '',
    descripcion: '',
    imagen_url: '',
    precio_venta: 0,
    stock_minimo: 0,
    codigo_fabricante: '',
    id_marca: 0,
    id_categoria: 0
  });

  const [marcas, setMarcas] = useState<Marca[]>([]);
  const [categorias, setCategorias] = useState<Categoria[]>([]);
  const [loading, setLoading] = useState(false);
  const [imageFile, setImageFile] = useState<File | null>(null);


  useEffect(() => {
    if (isOpen) {
      fetchOptions();
    }
  }, [isOpen]);

  useEffect(() => {
    if (product) {
      setFormData({
        sku: product.sku || '',
        nombre: product.nombre || '',
        descripcion: product.descripcion || '',
        imagen_url: product.imagen_url || '',
        precio_venta: product.precio_venta || 0,
        stock_minimo: product.stock_minimo || 0,
        codigo_fabricante: product.codigo_fabricante || '',
        id_marca: product.id_marca || (product.marca?.id) || 0,
        id_categoria: product.id_categoria || (product.categoria?.id) || 0
      });
      setImageFile(null);
    }
  }, [product]);

  const fetchOptions = async () => {
    try {

      const [marcasRes, catsRes] = await Promise.all([
        client.get('/productos/marcas'),
        client.get('/productos/categorias')
      ]);
      setMarcas(marcasRes.data);
      setCategorias(catsRes.data);
    } catch (e) {
      console.error("Error fetching options", e);
    } finally {

    }
  };

  const capitalize = (str: string) => str.replace(/\b\w/g, l => l.toUpperCase());

  const handleImageChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      if (file.size > 2 * 1024 * 1024) {
        alert("La imagen no debe exceder los 2MB");
        e.target.value = '';
        return;
      }
      setImageFile(file);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      let finalImageUrl = formData.imagen_url;

      if (imageFile) {
        const imageFormData = new FormData();
        imageFormData.append('file', imageFile);
        const uploadResp = await client.post('/productos/upload-image', imageFormData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        });
        finalImageUrl = uploadResp.data.url;
      }

      await onSave({ ...product, ...formData, imagen_url: finalImageUrl });
      onClose();
    } catch (error) {
      console.error("Error updating product", error);
      alert("Error al actualizar producto");
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <dialog open={isOpen}>
      <article>
        <header>
          <button aria-label="Close" rel="prev" onClick={onClose} type="button"></button>
          <h4>Edit Product</h4>
        </header>
        <form onSubmit={handleSubmit}>
          <div className="grid">
            <label>
              Name
              <input
                type="text"
                value={formData.nombre}
                onChange={e => setFormData({ ...formData, nombre: capitalize(e.target.value) })}
                required
              />
            </label>
            <label>
              Imagen (Opcional)
              <input type="file" accept="image/*" onChange={handleImageChange} />
            </label>
          </div>
          <label>
            Descripción
            <textarea
              rows={3}
              value={formData.descripcion}
              onChange={e => setFormData({ ...formData, descripcion: e.target.value })}
            />
          </label>
          <div className="grid">
            <label>
              SKU
              <input
                type="text"
                value={formData.sku}
                onChange={e => setFormData({ ...formData, sku: e.target.value })}
              />
            </label>
            <label>
              Manufacturer Code
              <input
                type="text"
                value={formData.codigo_fabricante}
                onChange={e => setFormData({ ...formData, codigo_fabricante: e.target.value })}
              />
            </label>
          </div>
          <div className="grid">
            <label>
              Brand
              <select
                value={formData.id_marca}
                onChange={e => setFormData({ ...formData, id_marca: Number(e.target.value) })}
              >
                <option value={0}>Select Brand...</option>
                {marcas.map(m => <option key={m.id} value={m.id}>{m.nombre}</option>)}
              </select>
            </label>
            <label>
              Category
              <select
                value={formData.id_categoria}
                onChange={e => setFormData({ ...formData, id_categoria: Number(e.target.value) })}
              >
                <option value={0}>Select Category...</option>
                {categorias.map(c => <option key={c.id} value={c.id}>{c.nombre}</option>)}
              </select>
            </label>
          </div>
          <div className="grid">
            <label>
              Price
              <input
                type="number"
                step="0.01"
                value={formData.precio_venta}
                onChange={e => setFormData({ ...formData, precio_venta: Number(e.target.value) })}
              />
            </label>
            <label>
              Min Stock
              <input
                type="number"
                value={formData.stock_minimo}
                onChange={e => setFormData({ ...formData, stock_minimo: Number(e.target.value) })}
              />
            </label>
          </div>
          <footer>
            <button type="button" className="secondary" onClick={onClose}>Cancel</button>
            <button type="submit" aria-busy={loading}>Save Changes</button>
          </footer>
        </form>
      </article>
    </dialog>
  );
}
