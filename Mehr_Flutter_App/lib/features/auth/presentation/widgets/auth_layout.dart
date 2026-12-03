import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_breakpoints.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/assets/app_assets.dart';
import '../../../../core/widgets/media/app_image.dart';
import 'brand_panel.dart';

/// Frame for the sign-in screens (ui_plan.md §4): a single centred column
/// up to 440 wide, plus a brand panel on the left on desktop widths.
class AuthLayout extends StatelessWidget {
  const AuthLayout({
    super.key,
    required this.title,
    required this.subtitle,
    required this.children,
  });

  final String title;
  final String subtitle;
  final List<Widget> children;

  @override
  Widget build(BuildContext context) {
    final size = context.windowSize;
    final text = Theme.of(context).textTheme;

    final form = SingleChildScrollView(
      padding: EdgeInsets.all(size.pagePadding),
      child: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: AppSizes.maxAuthWidth),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              if (size != WindowSize.expanded) ...[
                const _AppMark(),
                const SizedBox(height: AppSpacing.xxl),
              ],
              Semantics(
                header: true,
                child: Text(title, style: text.headlineMedium),
              ),
              const SizedBox(height: AppSpacing.xs),
              Text(
                subtitle,
                style: text.bodyLarge?.copyWith(color: text.bodyMedium?.color),
              ),
              const SizedBox(height: AppSpacing.xl),
              ...children,
            ],
          ),
        ),
      ),
    );

    return Scaffold(
      body: SafeArea(
        child: size == WindowSize.expanded
            ? Row(
                children: [
                  const Expanded(flex: 5, child: BrandPanel()),
                  Expanded(flex: 6, child: Center(child: form)),
                ],
              )
            : Center(child: form),
      ),
    );
  }
}

class _AppMark extends StatelessWidget {
  const _AppMark();

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        const AppImage(
          AppAssets.logoMark,
          width: 44,
          height: 44,
          borderRadius: 12,
        ),
        const SizedBox(width: AppSpacing.sm),
        Flexible(
          child: Text(
            'MediGuard AI',
            style: Theme.of(context).textTheme.titleLarge,
          ),
        ),
      ],
    );
  }
}
