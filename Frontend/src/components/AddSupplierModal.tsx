import { useState } from 'react';
import client from '../api/client';

interface AddSupplierModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: (supplier: any) => void;
}

export default function AddSupplierModal({ isOpen, onClose, onSuccess }: AddSupplierModalProps) {
  const [formData, setFormData] = useState({
    nombre: '',
    razon_social: '',
    ruc_nit: '',
    telefono: '',
    email: '',
    direccion: '',
    contacto_principal: '',
    notas: ''
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const resp = await client.post('/proveedores', formData);
      onSuccess(resp.data);
      setFormData({
        nombre: '', razon_social: '', ruc_nit: '', telefono: '',
        email: '', direccion: '', contacto_principal: '', notas: ''
      });
      onClose();
    } catch (error) {
      console.error('Error creating supplier:', error);
      alert('Error al crear el proveedor. Verifique que el RUC/NIT no esté duplicado.');
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <dialog open>
      <article style={{ width: '600px', maxWidth: '90vw' }}>
        <header>
          <a href="#close" aria-label="Close" className="close" onClick={onClose}></a>
          <strong>Nuevo Proveedor</strong>
        </header>
        <form onSubmit={handleSubmit}>
          <div className="grid">
            <label>
              Nombre Comercial
              <input type="text" required value={formData.nombre} onChange={e => setFormData({ ...formData, nombre: e.target.value })} />
            </label>
            <label>
              Razón Social
              <input type="text" required value={formData.razon_social} onChange={e => setFormData({ ...formData, razon_social: e.target.value })} />
            </label>
          </div>
          <div className="grid">
            <label>
              RUC / NIT
              <input type="text" required value={formData.ruc_nit} onChange={e => setFormData({ ...formData, ruc_nit: e.target.value })} />
            </label>
            <label>
              Sucursal / Contacto
              <input type="text" required value={formData.contacto_principal} onChange={e => setFormData({ ...formData, contacto_principal: e.target.value })} />
            </label>
          </div>
          <div className="grid">
            <label>
              Teléfono
              <input type="tel" required value={formData.telefono} onChange={e => setFormData({ ...formData, telefono: e.target.value })} />
            </label>
            <label>
              Email
              <input type="email" required value={formData.email} onChange={e => setFormData({ ...formData, email: e.target.value })} />
            </label>
          </div>
          <label>
            Dirección
            <input type="text" required value={formData.direccion} onChange={e => setFormData({ ...formData, direccion: e.target.value })} />
          </label>
          <label>
            Notas
            <textarea value={formData.notas} onChange={e => setFormData({ ...formData, notas: e.target.value })} />
          </label>
          <footer>
            <button type="button" className="secondary" onClick={onClose} disabled={loading}>Cancelar</button>
            <button type="submit" aria-busy={loading}>Guardar Proveedor</button>
          </footer>
        </form>
      </article>
    </dialog>
  );
}
