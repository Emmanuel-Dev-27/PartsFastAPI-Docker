import { useState, useEffect } from 'react';
import { Users, Mail, Phone, Eye } from 'lucide-react';
import client from '../api/client';
import CustomerDetailsModal from '../components/CustomerDetailsModal';

interface Customer {
  id: number;
  nombre: string;
  email: string;
  telefono: string;
  direccion: string | null;
  puntos_fidelidad: number;
}

export default function Customers() {
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedCustomer, setSelectedCustomer] = useState<Customer | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    const delayDebounceFn = setTimeout(() => {
      fetchCustomers(searchTerm);
    }, 500);

    return () => clearTimeout(delayDebounceFn);
  }, [searchTerm]);

  const fetchCustomers = async (query: string = '') => {
    setLoading(true);
    try {
      const response = await client.get('/clientes', {
        params: { q: query }
      });
      setCustomers(response.data);
    } catch (error) {
      console.error('Error fetching customers:', error);
    } finally {
      setLoading(false);
    }
  };

  const openDetails = (customer: Customer) => {
    setSelectedCustomer(customer);
    setIsModalOpen(true);
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <div>
          <hgroup>
            <h3>Directorio de Clientes</h3>
            <p>Gestiona la información y fidelidad de tus clientes</p>
          </hgroup>
        </div>
        <div style={{ display: 'flex', gap: '15px', alignItems: 'center' }}>
          <input
            type="search"
            placeholder="Buscar por nombre, email o ID..."
            style={{ marginBottom: 0, width: '300px' }}
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
          <button style={{ display: 'flex', gap: '8px', alignItems: 'center', marginBottom: 0 }}>
            <Users size={18} />
            Nuevo Cliente
          </button>
        </div>
      </div>

      {loading ? (
        <div aria-busy="true">Cargando clientes...</div>
      ) : (
        <figure>
          <table className="striped">
            <thead>
              <tr>
                <th>Nombre</th>
                <th>Contacto</th>
                <th>Puntos</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {customers.map((customer) => (
                <tr key={customer.id}>
                  <td>
                    <div style={{ fontWeight: 'bold' }}>{customer.nombre}</div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--pico-muted-color)' }}>ID: #{customer.id}</div>
                  </td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '5px', fontSize: '0.9rem' }}>
                      <Mail size={14} /> {customer.email}
                    </div>
                    {customer.telefono && (
                      <div style={{ display: 'flex', alignItems: 'center', gap: '5px', fontSize: '0.9rem' }}>
                        <Phone size={14} /> {customer.telefono}
                      </div>
                    )}
                  </td>
                  <td>
                    <span className="pips" style={{ backgroundColor: 'var(--pico-ins-color)', padding: '2px 8px', borderRadius: '10px', fontSize: '0.8rem', color: 'white' }}>
                      {customer.puntos_fidelidad} pts
                    </span>
                  </td>
                  <td>
                    <button
                      className="outline"
                      onClick={() => openDetails(customer)}
                      style={{ padding: '0.2rem 0.5rem', marginBottom: 0 }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                        <Eye size={16} />
                        Historial
                      </div>
                    </button>
                  </td>
                </tr>
              ))}
              {customers.length === 0 && (
                <tr>
                  <td colSpan={4} style={{ textAlign: 'center' }}>No hay clientes registrados en el sistema</td>
                </tr>
              )}
            </tbody>
          </table>
        </figure>
      )}

      {selectedCustomer && (
        <CustomerDetailsModal
          isOpen={isModalOpen}
          onClose={() => setIsModalOpen(false)}
          customer={selectedCustomer}
        />
      )}
    </div>
  );
}
