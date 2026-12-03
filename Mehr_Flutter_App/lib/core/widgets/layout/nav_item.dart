import 'package:material_ui/material_ui.dart';

/// One top-level navigation destination (D-021).
@immutable
class NavItem {
  const NavItem({
    required this.label,
    required this.icon,
    required this.selectedIcon,
  });

  final String label;
  final IconData icon;
  final IconData selectedIcon;
}
