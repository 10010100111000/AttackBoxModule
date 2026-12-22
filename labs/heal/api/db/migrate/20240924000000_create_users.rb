class CreateUsers < ActiveRecord::Migration[7.1]
  def change
    create_table :users do |t|
      t.string :email, null: false
      t.string :password_digest, null: false
      t.string :role, default: "user"
      t.string :username
      t.boolean :is_admin, default: false
      t.timestamps
    end
    add_index :users, :email, unique: true
    add_index :users, :username
  end
end
