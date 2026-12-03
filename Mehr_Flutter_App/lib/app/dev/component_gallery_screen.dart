import 'package:material_ui/material_ui.dart';

import '../../core/widgets/buttons/app_button.dart';
import '../../core/widgets/feedback/notice_banner.dart';
import '../../core/widgets/feedback/state_views.dart';
import '../../core/widgets/fields/app_text_field.dart';
import '../../core/widgets/fields/password_field.dart';
import '../../core/widgets/layout/app_card.dart';
import '../../core/widgets/layout/app_scaffold.dart';
import '../../core/widgets/layout/section_header.dart';
import '../../core/widgets/status/status_chip.dart';
import '../../core/widgets/status/status_kind.dart';
import '../theme/app_icons.dart';
import '../theme/app_spacing.dart';

/// Debug-only catalogue of the design system, used to review components at
/// each breakpoint and in light/dark mode. Not reachable in release builds.
class ComponentGalleryScreen extends StatelessWidget {
  const ComponentGalleryScreen({super.key});

  @override
  Widget build(BuildContext context) {
    const gap = SizedBox(height: AppSpacing.xl);
    return AppScaffold(
      title: 'Component gallery',
      demoReason: 'Components are shown with sample values.',
      body: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          const SectionHeader(title: 'Status'),
          Wrap(
            spacing: AppSpacing.xs,
            runSpacing: AppSpacing.xs,
            children: [for (final kind in StatusKind.values) StatusChip(kind)],
          ),
          gap,
          const SectionHeader(title: 'Buttons'),
          ..._spaced([
            AppCard(onTap: () {}, child: const Text('Tappable card')),
            AppButton(
              label: 'Mark as taken',
              icon: AppIcons.taken,
              onPressed: () {},
            ),
            AppButton(
              label: 'Remind me later',
              variant: AppButtonVariant.secondary,
              onPressed: () {},
            ),
            AppButton(
              label: 'Skip dose',
              variant: AppButtonVariant.tertiary,
              onPressed: () {},
            ),
            const AppButton(label: 'Log in', isLoading: true, onPressed: null),
            const AppButton(label: 'Confirm prescription', onPressed: null),
          ]),
          gap,
          const SectionHeader(title: 'Fields'),
          ..._spaced(const [
            AppTextField(label: 'Email', hint: 'name@example.com'),
            PasswordField(label: 'Password'),
            AppTextField(label: 'Dosage', needsReview: true),
          ]),
          gap,
          const SectionHeader(
            title: 'Notices',
            actionLabel: 'See all',
            onAction: null,
          ),
          ..._spaced(const [
            NoticeBanner(
              message:
                  'Please check the extracted details. OCR can make mistakes.',
              tone: NoticeTone.warning,
            ),
            NoticeBanner(
              message: 'Reminders follow the time zone on your phone.',
            ),
          ]),
          gap,
          const SizedBox(
            height: 320,
            child: ErrorView(
              message: "Can't reach the server. Check your connection and try again.",
              onRetry: _noop,
            ),
          ),
        ],
      ),
    );
  }

  static void _noop() {}

  static List<Widget> _spaced(List<Widget> children) => [
    for (final child in children) ...[
      child,
      const SizedBox(height: AppSpacing.sm),
    ],
  ];
}
