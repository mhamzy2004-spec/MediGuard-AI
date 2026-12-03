import 'package:flutter/foundation.dart';

enum UserRole {
  patient('Patient'),
  caregiver('Caregiver'),
  doctor('Doctor'),
  admin('Admin');

  const UserRole(this.label);

  final String label;

  static UserRole fromJson(String value) =>
      values.firstWhere((r) => r.name == value, orElse: () => UserRole.patient);
}

/// Signed-in account, from `GET /auth/me`.
@immutable
class User {
  const User({
    required this.id,
    required this.fullName,
    required this.email,
    required this.role,
  });

  factory User.fromJson(Map<String, dynamic> json) => User(
    id: json['id'] as int,
    fullName: json['full_name'] as String,
    email: json['email'] as String,
    role: UserRole.fromJson(json['role'] as String),
  );

  final int id;
  final String fullName;
  final String email;
  final UserRole role;

  String get firstName => fullName.trim().split(RegExp(r'\s+')).first;
}
