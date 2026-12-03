import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/shell/top_bar_actions.dart';
import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/feedback/confirm_sheet.dart';
import '../../../../core/widgets/layout/app_card.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';
import '../../../auth/data/user.dart';
import '../../../auth/presentation/providers/session_provider.dart';

/// S6 Profile (minimal, pulled forward from batch C so users can log out):
/// account details from `/auth/me` and Log out. Editing arrives with the
/// backend profile endpoints (G-06).
class ProfileScreen extends ConsumerWidget {
  const ProfileScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final user = ref.watch(sessionProvider).value;
    final text = Theme.of(context).textTheme;
    final scheme = Theme.of(context).colorScheme;
    if (user == null) return const SizedBox.shrink();

    final initials = user.fullName
        .trim()
        .split(RegExp(r'\s+'))
        .take(2)
        .map((w) => w[0])
        .join()
        .toUpperCase();

    return AppScaffold(
      title: 'Profile',
      actions: const [TopBarActions()],
      maxWidth: AppSizes.maxFormWidth,
      body: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          AppCard(
            child: Row(
              children: [
                ExcludeSemantics(
                  child: CircleAvatar(
                    radius: 32,
                    backgroundColor: scheme.primaryContainer,
                    child: Text(
                      initials,
                      style: text.titleLarge?.copyWith(
                        color: scheme.onPrimaryContainer,
                      ),
                    ),
                  ),
                ),
                const SizedBox(width: AppSpacing.md),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(user.fullName, style: text.titleLarge),
                      Text(user.email, style: text.bodyMedium),
                      const SizedBox(height: AppSpacing.xs),
                      Row(
                        children: [
                          Icon(
                            user.role == UserRole.caregiver
                                ? AppIcons.caregiver
                                : AppIcons.patient,
                            size: 20,
                            color: scheme.primary,
                          ),
                          const SizedBox(width: AppSpacing.xxs),
                          Flexible(
                            child: Text(
                              '${user.role.label} account',
                              style: text.labelLarge?.copyWith(
                                color: scheme.primary,
                              ),
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: AppSpacing.xl),
          AppButton(
            label: 'Log out',
            variant: AppButtonVariant.secondary,
            onPressed: () async {
              final confirmed = await showConfirmSheet(
                context,
                title: 'Log out?',
                message:
                    'You will need your email and password to log back in.',
                confirmLabel: 'Log out',
                cancelLabel: 'Stay logged in',
              );
              if (confirmed) await ref.read(sessionProvider.notifier).logout();
            },
          ),
        ],
      ),
    );
  }
}
