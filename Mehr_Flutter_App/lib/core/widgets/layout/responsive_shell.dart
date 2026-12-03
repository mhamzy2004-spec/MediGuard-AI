import 'package:material_ui/material_ui.dart';

import '../../../app/theme/app_breakpoints.dart';
import '../../../app/theme/app_spacing.dart';
import '../../../app/theme/app_tokens.dart';
import '../../assets/app_assets.dart';
import '../media/app_image.dart';
import 'nav_item.dart';

/// Top-level navigation that adapts to width (D-022): a bottom bar on
/// phones, a rail on tablets and an extended rail with the logo on desktop.
class ResponsiveShell extends StatelessWidget {
  const ResponsiveShell({
    super.key,
    required this.items,
    required this.selectedIndex,
    required this.onSelected,
    required this.child,
  });

  final List<NavItem> items;
  final int selectedIndex;
  final ValueChanged<int> onSelected;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final size = context.windowSize;

    if (size == WindowSize.compact) {
      return Scaffold(
        body: child,
        // White bar with a hairline on top; the selected tab is shown by a
        // filled teal icon and a bold label, not a coloured pill (D-040).
        bottomNavigationBar: DecoratedBox(
          decoration: BoxDecoration(
            border: Border(top: BorderSide(color: context.tokens.hairline)),
          ),
          child: NavigationBar(
            selectedIndex: selectedIndex,
            onDestinationSelected: onSelected,
            destinations: [
              for (final item in items)
                NavigationDestination(
                  icon: Icon(item.icon),
                  selectedIcon: Icon(item.selectedIcon),
                  label: item.label,
                ),
            ],
          ),
        ),
      );
    }

    final extended = size == WindowSize.expanded;
    return Scaffold(
      body: Row(
        children: [
          SafeArea(
            child: NavigationRail(
              extended: extended,
              minExtendedWidth: 232,
              selectedIndex: selectedIndex,
              onDestinationSelected: onSelected,
              labelType: extended
                  ? NavigationRailLabelType.none
                  : NavigationRailLabelType.all,
              leading: _RailBrand(showName: extended),
              destinations: [
                for (final item in items)
                  NavigationRailDestination(
                    icon: Icon(item.icon),
                    selectedIcon: Icon(item.selectedIcon),
                    label: Text(item.label),
                  ),
              ],
            ),
          ),
          const VerticalDivider(width: 1),
          Expanded(child: child),
        ],
      ),
    );
  }
}

class _RailBrand extends StatelessWidget {
  const _RailBrand({required this.showName});

  final bool showName;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: AppSpacing.lg),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          const AppImage(
            AppAssets.logoMark,
            width: 36,
            height: 36,
            borderRadius: 10,
          ),
          if (showName) ...[
            const SizedBox(width: AppSpacing.sm),
            Flexible(
              child: Text(
                'MediGuard AI',
                style: Theme.of(context).textTheme.titleMedium,
              ),
            ),
          ],
        ],
      ),
    );
  }
}
