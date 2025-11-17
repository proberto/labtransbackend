"""
Script de migração para atualizar tabela reservations
Remove colunas local/sala e adiciona room_id
"""
from sqlalchemy import text
from app.database import engine, SessionLocal


def migrate_reservations():
    """Migra a tabela reservations para usar room_id"""
    db = SessionLocal()
    try:
        with engine.connect() as conn:
            # Verificar se a coluna room_id já existe
            result = conn.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='reservations' AND column_name='room_id'
            """))
            
            room_id_exists = result.fetchone()
            
            if room_id_exists:
                print("ℹ️  Coluna room_id já existe. Verificando se precisa limpar dados...")
                # Verificar se há reservas sem room_id
                result = conn.execute(text("""
                    SELECT COUNT(*) FROM reservations WHERE room_id IS NULL
                """))
                count = result.fetchone()[0]
                
                if count > 0:
                    print(f"  ⚠️  Existem {count} reservas sem room_id. Removendo...")
                    conn.execute(text("DELETE FROM reservations WHERE room_id IS NULL"))
                    conn.commit()
                    print(f"  ✅ {count} reservas antigas removidas")
                
                # Verificar se room_id é NOT NULL
                result = conn.execute(text("""
                    SELECT is_nullable 
                    FROM information_schema.columns 
                    WHERE table_name='reservations' AND column_name='room_id'
                """))
                is_nullable = result.fetchone()[0]
                
                if is_nullable == 'YES':
                    print("  → Tornando room_id obrigatório...")
                    conn.execute(text("""
                        ALTER TABLE reservations 
                        ALTER COLUMN room_id SET NOT NULL
                    """))
                    conn.commit()
                    print("  ✅ room_id agora é obrigatório")
                
                # Verificar se colunas antigas ainda existem
                result = conn.execute(text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name='reservations' AND column_name IN ('local', 'sala')
                """))
                old_columns = [row[0] for row in result.fetchall()]
                
                if old_columns:
                    print(f"  → Removendo colunas antigas: {', '.join(old_columns)}...")
                    for col in old_columns:
                        conn.execute(text(f"ALTER TABLE reservations DROP COLUMN IF EXISTS {col}"))
                    conn.commit()
                    print("  ✅ Colunas antigas removidas")
                
                print("✅ Migração concluída!")
                return
            
            print("🔄 Iniciando migração da tabela reservations...")
            
            # 1. Adicionar coluna room_id
            print("  → Adicionando coluna room_id...")
            conn.execute(text("""
                ALTER TABLE reservations 
                ADD COLUMN room_id INTEGER
            """))
            conn.commit()
            
            # 2. Criar foreign key constraint (se não existir)
            print("  → Criando foreign key constraint...")
            try:
                conn.execute(text("""
                    ALTER TABLE reservations 
                    ADD CONSTRAINT fk_reservations_room 
                    FOREIGN KEY (room_id) REFERENCES rooms(id)
                """))
                conn.commit()
            except Exception as e:
                print(f"  ⚠️  Foreign key pode já existir: {e}")
            
            # 3. Migrar dados existentes (se houver)
            # Buscar todas as reservas e tentar encontrar room_id correspondente
            print("  → Migrando dados existentes...")
            result = conn.execute(text("""
                SELECT id, local, sala 
                FROM reservations 
                WHERE room_id IS NULL
            """))
            
            reservations_to_migrate = result.fetchall()
            if reservations_to_migrate:
                print(f"  → Encontradas {len(reservations_to_migrate)} reservas para migrar...")
                for res_id, local_name, sala_name in reservations_to_migrate:
                    # Buscar location
                    loc_result = conn.execute(text("""
                        SELECT id FROM locations WHERE name = :local_name
                    """), {"local_name": local_name})
                    location = loc_result.fetchone()
                    
                    if location:
                        # Buscar room
                        room_result = conn.execute(text("""
                            SELECT id FROM rooms 
                            WHERE location_id = :loc_id AND name = :sala_name
                        """), {"loc_id": location[0], "sala_name": sala_name})
                        room = room_result.fetchone()
                        
                        if room:
                            conn.execute(text("""
                                UPDATE reservations 
                                SET room_id = :room_id 
                                WHERE id = :res_id
                            """), {"room_id": room[0], "res_id": res_id})
                            print(f"    ✅ Reserva {res_id}: {local_name} / {sala_name} → room_id {room[0]}")
                        else:
                            print(f"    ⚠️  Reserva {res_id}: Sala '{sala_name}' não encontrada em '{local_name}'")
                    else:
                        print(f"    ⚠️  Reserva {res_id}: Local '{local_name}' não encontrado")
                
                conn.commit()
            else:
                print("  → Nenhuma reserva existente para migrar")
            
            # 4. Verificar se há reservas sem room_id antes de tornar NOT NULL
            result = conn.execute(text("""
                SELECT COUNT(*) FROM reservations WHERE room_id IS NULL
            """))
            count = result.fetchone()[0]
            
            if count > 0:
                print(f"  ⚠️  Existem {count} reservas sem room_id. Removendo...")
                conn.execute(text("DELETE FROM reservations WHERE room_id IS NULL"))
                conn.commit()
                print(f"  ✅ {count} reservas antigas removidas")
            
            # 5. Tornar room_id NOT NULL (após limpar dados)
            print("  → Tornando room_id obrigatório...")
            conn.execute(text("""
                ALTER TABLE reservations 
                ALTER COLUMN room_id SET NOT NULL
            """))
            conn.commit()
            
            # 6. Remover colunas antigas (se existirem)
            print("  → Removendo colunas antigas (local, sala)...")
            try:
                conn.execute(text("ALTER TABLE reservations DROP COLUMN IF EXISTS local"))
                conn.execute(text("ALTER TABLE reservations DROP COLUMN IF EXISTS sala"))
                conn.commit()
                print("  ✅ Colunas antigas removidas")
            except Exception as e:
                print(f"  ⚠️  Erro ao remover colunas: {e}")
            
            print("✅ Migração concluída com sucesso!")
            
    except Exception as e:
        print(f"❌ Erro na migração: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    migrate_reservations()

