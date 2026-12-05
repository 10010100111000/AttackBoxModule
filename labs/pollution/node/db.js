'use strict';

const { Sequelize, DataTypes } = require('sequelize');

const sequelize = new Sequelize('pollution_api', 'webapp_user', 'Str0ngP4ssw0rdB*12@1', {
  host: '127.0.0.1',
  dialect: 'mysql',
  logging: false,
  pool: { max: 5, min: 0, idle: 10000 }
});

const User = sequelize.define('User', {
  id: { type: DataTypes.INTEGER.UNSIGNED, primaryKey: true, autoIncrement: true },
  username: { type: DataTypes.STRING(64), allowNull: false, unique: true },
  password: { type: DataTypes.STRING(255), allowNull: false },
  role: { type: DataTypes.STRING(16), allowNull: false, defaultValue: 'user' }
}, {
  tableName: 'users',
  timestamps: true
});

const Message = sequelize.define('Message', {
  id: { type: DataTypes.INTEGER.UNSIGNED, primaryKey: true, autoIncrement: true },
  text: { type: DataTypes.TEXT, allowNull: false },
  user_sent: { type: DataTypes.STRING(64), allowNull: false }
}, {
  tableName: 'messages',
  timestamps: true
});

module.exports = { sequelize, User, Message };
