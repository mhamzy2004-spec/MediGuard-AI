
import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_breakpoints.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/assets/app_assets.dart';
import '../../../../core/widgets/media/app_image.dart';
import 'brand_panel.dart';

/// Responsive authentication layout for MediGuard AI.
/// Supports mobile, tablet and desktop screens.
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
          constraints: const BoxConstraints(
            maxWidth: AppSizes.maxAuthWidth,
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              if (size != WindowSize.expanded) ...[
                const _AppMark(),
                const SizedBox(height: AppSpacing.xxl),
              ],
              Semantics(
                header: true,
                child: Text(
                  title,
                  style: text.headlineMedium,
                ),
              ),
              const SizedBox(height: AppSpacing.xs),
              Text(
                subtitle,
                style: text.bodyLarge?.copyWith(
                  color: text.bodyMedium?.color,
                ),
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
                  const Expanded(
                    flex: 5,
                    child: BrandPanel(),
                  ),
                  Expanded(
                    flex: 6,
                    child: Center(child: form),
                  ),
                ],
              )
            : Center(child: form),
      ),
    );
  }
}

/// MediGuard AI branding for mobile and tablet screens.
class _AppMark extends StatelessWidget {
  const _AppMark();

  @override
  Widget build(BuildContext context) {
    return const Center(
      child: AppImage(
        AppAssets.logoMark,
        width: 200,
        height: 200,
        fit: BoxFit.contain,
        borderRadius: 20,
      ),
    );
  }
}
