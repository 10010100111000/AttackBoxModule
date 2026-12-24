'use strict';
const { buildSchema } = require('graphql');
module.exports = buildSchema([
  'type User { id: ID! email: String! role: String! inviteCode: String verified: Boolean! }',
  'type IncidentReport { id: ID! title: String! details: String! evidenceUrl: String status: String! createdAt: String! }',
  'type Upload { filename: String! mimeType: String! createdAt: String! }',
  'type Query { user(email: String!): User me: User incidentReports: [IncidentReport!]! uploads: [Upload!]! }',
  'type Mutation { register(email: String!, password: String!): User login(email: String!, password: String!): User verifyAccount(inviteCode: String!): User submitIncidentReport(title: String!, details: String!, evidenceUrl: String): IncidentReport updateIncidentReportStatus(id: ID!, status: String!): IncidentReport }'
].join('\n'));
