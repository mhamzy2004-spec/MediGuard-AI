import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import 'routes.dart';

/// Opens detail screens inside the current tab, so the tab bar and the
/// selected tab stay as they are (D-036).
extension TabNavigation on BuildContext {
  String get _tabRoot => Routes.tabRoot(GoRouterState.of(this).uri.path);

  Future<T?> pushInTab<T>(String subPath) => push<T>('$_tabRoot/$subPath');

  void replaceInTab(String subPath) => pushReplacement('$_tabRoot/$subPath');
}
