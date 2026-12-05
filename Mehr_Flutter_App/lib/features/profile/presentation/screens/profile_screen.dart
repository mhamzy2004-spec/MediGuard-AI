import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/shell/top_bar_actions.dart';
import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';

import '../../../../core/config/demo_mode.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/feedback/confirm_sheet.dart';
import '../../../../core/widgets/layout/app_card.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';

import '../../../auth/data/user.dart';
import '../../../auth/presentation/providers/session_provider.dart';
import '../../../caregiver/presentation/screens/linked_caregivers_screen.dart';

import '../providers/profile_provider.dart';
import 'edit_profile_screen.dart';
import 'change_password_screen.dart';

class ProfileScreen extends ConsumerWidget {
  const ProfileScreen({super.key});

  String _formatDate(DateTime? date) {
    if (date == null) return 'Not provided';

    return '${date.day.toString().padLeft(2, '0')}/'
        '${date.month.toString().padLeft(2, '0')}/'
        '${date.year}';
  }

  String _displayValue(String? value) {
    if (value == null || value.trim().isEmpty) {
      return 'Not provided';
    }

    return value;
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final user = ref.watch(sessionProvider).value;
    final profileState = ref.watch(profileProvider);
    final demoMode = ref.watch(demoModeProvider);

    final text = Theme.of(context).textTheme;
    final scheme = Theme.of(context).colorScheme;

    if (user == null) {
      return const SizedBox.shrink();
    }

    final loadedProfile = profileState.value;

    final profile = loadedProfile?.id == user.id ? loadedProfile : null;

    final fullName = profile?.fullName ?? user.fullName;
    final email = profile?.email ?? user.email;

    final initials = fullName
        .trim()
        .split(RegExp(r'\s+'))
        .where((word) => word.isNotEmpty)
        .take(2)
        .map((word) => word[0])
        .join()
        .toUpperCase();

    return AppScaffold(
      title: 'Profile',
      actions: const [TopBarActions()],
      maxWidth: AppSizes.maxFormWidth,
      body: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          // Account information
          AppCard(
            child: Row(
              children: [
                ExcludeSemantics(
                  child: CircleAvatar(
                    radius: 32,
                    backgroundColor: scheme.primaryContainer,
                    child: Text(
                      initials.isEmpty ? 'U' : initials,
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
                      Text(fullName, style: text.titleLarge),

                      Text(email, style: text.bodyMedium),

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

          const SizedBox(height: AppSpacing.md),

          // Live profile information
          if (!demoMode)
            profileState.when(
              loading: () => const Center(child: CircularProgressIndicator()),

              error: (error, stackTrace) => AppCard(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Unable to load profile', style: text.titleMedium),

                    const SizedBox(height: AppSpacing.sm),

                    const Text('Please check your connection and try again.'),

                    const SizedBox(height: AppSpacing.md),

                    AppButton(
                      label: 'Retry',
                      onPressed: () {
                        ref.invalidate(profileProvider);
                      },
                    ),
                  ],
                ),
              ),

              data: (profile) {
                if (profile == null || profile.id != user.id) {
                  return const SizedBox.shrink();
                }

                return Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    // Profile completion status
                    if (!profile.isComplete) ...[
                      AppCard(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Row(
                              children: [
                                Icon(Icons.info_outline, color: scheme.primary),

                                const SizedBox(width: AppSpacing.sm),

                                Expanded(
                                  child: Text(
                                    'Complete your profile',
                                    style: text.titleMedium,
                                  ),
                                ),
                              ],
                            ),

                            const SizedBox(height: AppSpacing.sm),

                            const Text(
                              'Some personal information is missing '
                              'from your profile.',
                            ),
                          ],
                        ),
                      ),

                      const SizedBox(height: AppSpacing.md),
                    ],

                    // Personal information
                    AppCard(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text('Personal Information', style: text.titleMedium),

                          const SizedBox(height: AppSpacing.md),

                          _ProfileDetail(
                            icon: Icons.person_outline,
                            label: 'Full name',
                            value: profile.fullName,
                          ),

                          const Divider(),

                          _ProfileDetail(
                            icon: Icons.email_outlined,
                            label: 'Email address',
                            value: profile.email,
                          ),

                          const Divider(),

                          _ProfileDetail(
                            icon: Icons.phone_outlined,
                            label: 'Phone number',
                            value: _displayValue(profile.phoneNumber),
                          ),

                          // Patient-specific information
                          if (profile.isPatient) ...[
                            const Divider(),

                            _ProfileDetail(
                              icon: Icons.calendar_today_outlined,
                              label: 'Date of birth',
                              value: _formatDate(profile.dateOfBirth),
                            ),

                            const Divider(),

                            _ProfileDetail(
                              icon: Icons.person_outline,
                              label: 'Gender',
                              value: _displayValue(profile.gender),
                            ),
                          ],

                          const Divider(),

                          _ProfileDetail(
                            icon: Icons.verified_user_outlined,
                            label: 'Account status',
                            value: profile.isActive ? 'Active' : 'Inactive',
                          ),
                        ],
                      ),
                    ),

                    const SizedBox(height: AppSpacing.md),

                    // Edit Profile
                    AppButton(
                      label: 'Edit Profile',
                      icon: Icons.edit_outlined,
                      onPressed: () {
                        Navigator.of(context).push(
                          MaterialPageRoute(
                            builder: (_) => EditProfileScreen(profile: profile),
                          ),
                        );
                      },
                    ),

                    const SizedBox(height: AppSpacing.xl),

                    // Account security
                    AppCard(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text('Account Security', style: text.titleMedium),

                          const SizedBox(height: AppSpacing.sm),

                          const Text(
                            'Manage your password and protect '
                            'your MediGuard AI account.',
                          ),

                          const SizedBox(height: AppSpacing.md),

                          AppButton(
                            label: 'Change Password',
                            icon: Icons.lock_outline,
                            variant: AppButtonVariant.secondary,
                            onPressed: () {
                              Navigator.of(context).push(
                                MaterialPageRoute(
                                  builder: (_) => const ChangePasswordScreen(),
                                ),
                              );
                            },
                          ),
                        ],
                      ),
                    ),
                  ],
                );
              },
            ),
          // Patient Caregiver management
          if (!demoMode && user.role == UserRole.patient) ...[
            AppCard(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,

                children: [
                  Row(
                    children: [
                      Icon(
                        Icons.volunteer_activism_outlined,
                        color: scheme.primary,
                      ),

                      const SizedBox(width: AppSpacing.sm),

                      Expanded(
                        child: Text(
                          'Caregiver Management',
                          style: text.titleMedium,
                        ),
                      ),
                    ],
                  ),

                  const SizedBox(height: AppSpacing.sm),

                  const Text(
                    'Manage incoming linking requests, '
                    'approved Caregivers and access to '
                    'your medication information.',
                  ),

                  const SizedBox(height: AppSpacing.md),

                  AppButton(
                    label: 'Manage Caregivers',
                    icon: Icons.people_outline,
                    variant: AppButtonVariant.secondary,

                    onPressed: () {
                      Navigator.of(context).push(
                        MaterialPageRoute(
                          builder: (_) => const LinkedCaregiversScreen(),
                        ),
                      );
                    },
                  ),
                ],
              ),
            ),

            const SizedBox(height: AppSpacing.xl),
          ],
          const SizedBox(height: AppSpacing.xl),
          // Linked caregivers (for patients)
          // Logout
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

              if (!context.mounted) return;

              if (confirmed) {
                await ref.read(sessionProvider.notifier).logout();
              }
            },
          ),
        ],
      ),
    );
  }
}

// Reusable profile information row
class _ProfileDetail extends StatelessWidget {
  const _ProfileDetail({
    required this.icon,
    required this.label,
    required this.value,
  });

  final IconData icon;
  final String label;
  final String value;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final scheme = Theme.of(context).colorScheme;

    return Padding(
      padding: const EdgeInsets.symmetric(vertical: AppSpacing.sm),
      child: Row(
        children: [
          Icon(icon, color: scheme.primary, size: 22),

          const SizedBox(width: AppSpacing.md),

          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(label, style: text.labelMedium),

                const SizedBox(height: AppSpacing.xxs),

                Text(value, style: text.bodyLarge),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
