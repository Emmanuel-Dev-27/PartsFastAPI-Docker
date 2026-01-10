import { useState, useEffect } from 'react';
import { UserPlus, Trash2, Shield, User as UserIcon } from 'lucide-react';
import client from '../api/client';

interface User {
  id: number;
  username: string;
  email: string;
  full_name: string | null;
  role: string;
}

export default function UserManagement() {
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [editingUser, setEditingUser] = useState<User | null>(null);
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    full_name: '',
    role: 'VENDEDOR'
  });

  useEffect(() => {
    fetchUsers();
  }, []);

  const fetchUsers = async () => {
    try {
      const response = await client.get('/auth/users');
      setUsers(response.data);
    } catch (error) {
      console.error('Error fetching users:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleAddClick = () => {
    setEditingUser(null);
    setFormData({
      username: '',
      email: '',
      password: '',
      full_name: '',
      role: 'VENDEDOR'
    });
    setShowModal(true);
  };

  const handleEditClick = (user: User) => {
    setEditingUser(user);
    setFormData({
      username: user.username,
      email: user.email,
      password: '',
      full_name: user.full_name || '',
      role: user.role
    });
    setShowModal(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      if (editingUser) {
        // Prepare data for patch, only send what's allowed and changed
        const updateData: any = {
          email: formData.email,
          full_name: formData.full_name,
          role: formData.role
        };
        if (formData.password) {
          updateData.password = formData.password;
        }
        await client.patch(`/auth/users/${editingUser.id}`, updateData);
      } else {
        await client.post('/auth/users', formData);
      }
      setShowModal(false);
      fetchUsers();
    } catch (error) {
      console.error('Error saving user:', error);
      alert('Error al guardar usuario');
    }
  };

  const handleDeleteUser = async (userId: number) => {
    if (!window.confirm('¿Está seguro de que desea eliminar este usuario?')) return;
    try {
      await client.delete(`/auth/users/${userId}`);
      fetchUsers();
    } catch (error) {
      console.error('Error deleting user:', error);
      alert('Error al eliminar usuario');
    }
  };

  return (
    <div className="user-management">
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h3>Gestión de Usuarios</h3>
        <button onClick={handleAddClick} style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
          <UserPlus size={18} />
          Nuevo Usuario
        </button>
      </header>

      {loading ? (
        <div aria-busy="true">Cargando usuarios...</div>
      ) : (
        <figure>
          <table className="striped">
            <thead>
              <tr>
                <th>Usuario</th>
                <th>Nombre</th>
                <th>Email</th>
                <th>Rol</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {users.map(user => (
                <tr key={user.id}>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                      <UserIcon size={16} />
                      {user.username}
                    </div>
                  </td>
                  <td>{user.full_name || '-'}</td>
                  <td>{user.email}</td>
                  <td>
                    <span style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
                      <Shield size={14} />
                      {user.role}
                    </span>
                  </td>
                  <td>
                    <div style={{ display: 'flex', gap: '10px' }}>
                      <button
                        className="outline"
                        onClick={() => handleEditClick(user)}
                        style={{ padding: '0.2rem 0.5rem' }}
                      >
                        Editar
                      </button>
                      <button
                        className="outline secondary"
                        onClick={() => handleDeleteUser(user.id)}
                        style={{ padding: '0.2rem 0.5rem' }}
                      >
                        <Trash2 size={16} />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </figure>
      )}

      {showModal && (
        <dialog open>
          <article>
            <header>
              <a href="#close" aria-label="Close" className="close" onClick={() => setShowModal(false)}></a>
              {editingUser ? `Editar Usuario: ${editingUser.username}` : 'Registrar Nuevo Usuario'}
            </header>
            <form onSubmit={handleSubmit}>
              <div className="grid">
                <label>
                  Usuario
                  <input name="username" value={formData.username} onChange={handleInputChange} required disabled={!!editingUser} />
                </label>
                <label>
                  Email
                  <input type="email" name="email" value={formData.email} onChange={handleInputChange} required />
                </label>
              </div>
              <div className="grid">
                <label>
                  {editingUser ? 'Nueva Contraseña (opcional)' : 'Contraseña'}
                  <input type="password" name="password" value={formData.password} onChange={handleInputChange} required={!editingUser} />
                </label>
                <label>
                  Nombre Completo
                  <input name="full_name" value={formData.full_name} onChange={handleInputChange} />
                </label>
              </div>
              <label>
                Rol
                <select name="role" value={formData.role} onChange={handleInputChange}>
                  <option value="ADMIN">ADMIN</option>
                  <option value="GERENTE">GERENTE</option>
                  <option value="VENDEDOR">VENDEDOR</option>
                  <option value="ALMACENISTA">ALMACENISTA</option>
                </select>
              </label>
              <footer>
                <button type="button" className="secondary" onClick={() => setShowModal(false)}>Cancelar</button>
                <button type="submit">Guardar Cambios</button>
              </footer>
            </form>
          </article>
        </dialog>
      )}
    </div>
  );
}
