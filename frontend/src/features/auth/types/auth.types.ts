export interface UsuarioAuth {
  id: number
  username: string
  full_name: string
  email: string
  role: 'user' | 'admin'
  disabled: boolean
  created_at: string
}

export interface UsuarioAdmin extends UsuarioAuth {
  // UserAdminPublic tiene el mismo contrato que UserPublic en la API TPI.
}

export interface RegisterPayload {
  username: string
  full_name: string
  email: string
  password: string
}
