'use strict';

module.exports = [
  'type User { id: ID! email: String! role: String! inviteCode: String verified: Boolean! }',
  'type IncidentReport { id: ID! title: String! details: String! evidenceUrl: String submittedAt: String! status: String! }',
  'type Upload { id: ID! filename: String! size: Int! uploadDate: String! uploadedBy: ID! }',
  'type Query { user(email: String!): User me: User incidentReports: [IncidentReport!]! uploads: [Upload!]! }',
  'type Mutation { register(email: String!, password: String!): User login(email: String!, password: String!): User verifyAccount(inviteCode: String!): User submitIncidentReport(title: String!, details: String!, evidenceUrl: String): IncidentReport updateIncidentReportStatus(id: ID!, status: String!): IncidentReport }'
].join('\n');
