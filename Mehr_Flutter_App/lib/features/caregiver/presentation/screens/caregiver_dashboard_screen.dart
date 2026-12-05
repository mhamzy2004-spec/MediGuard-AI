import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/utils/clock.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/buttons/app_button.dart';
import '../../../../core/widgets/layout/app_card.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';

import '../../../auth/presentation/providers/session_provider.dart';
import '../../../dashboard/presentation/widgets/complete_profile_card.dart';

import '../providers/caregiver_provider.dart';

class CaregiverDashboardScreen extends ConsumerWidget {
  const CaregiverDashboardScreen({super.key});

  static String greeting(DateTime now) => switch (now.hour) {
    < 12 => 'Good morning',
    < 17 => 'Good afternoon',
    _ => 'Good evening',
  };

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final now = ref.watch(clockProvider)();
    final user = ref.watch(sessionProvider).value;
    final name = user?.firstName ?? '';

    // Retrieve live dashboard statistics.
    final summaryState = ref.watch(caregiverDashboardSummaryProvider);

    final summary = summaryState.isLoading || summaryState.hasError
        ? null
        : summaryState.value;

    final linkedPatients = summaryState.isLoading
        ? '...'
        : summary?.linkedPatients.toString() ?? '—';

    final pendingRequests = summaryState.isLoading
        ? '...'
        : summary?.pendingRequests.toString() ?? '—';

    final text = Theme.of(context).textTheme;
    final scheme = Theme.of(context).colorScheme;

    return AppScaffold(
      title: name.isEmpty ? greeting(now) : '${greeting(now)}, $name',

      subtitle: Formatters.shortDay(now),

      maxWidth: AppSizes.maxContentWidth,

      // Refresh dashboard statistics.
      actions: [
        IconButton(
          tooltip: 'Refresh Dashboard',
          icon: const Icon(Icons.refresh),
          onPressed: () {
            ref.invalidate(caregiverDashboardSummaryProvider);

            ref.invalidate(linkedPatientsProvider);
            ref.invalidate(sentRequestsProvider);
          },
        ),
      ],

      body: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          // Reusable profile completion card.
          const CompleteProfileCard(),

          // Welcome section.
          AppCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    CircleAvatar(
                      radius: 28,
                      backgroundColor: scheme.primaryContainer,
                      child: Icon(
                        Icons.volunteer_activism_outlined,
                        color: scheme.onPrimaryContainer,
                        size: 30,
                      ),
                    ),

                    const SizedBox(width: AppSpacing.md),

                    Expanded(
                      child: Text(
                        'Caregiver Dashboard',
                        style: text.titleLarge,
                      ),
                    ),
                  ],
                ),

                const SizedBox(height: AppSpacing.md),

                const Text(
                  'Manage your linked patients, monitor '
                  'medication adherence and stay informed '
                  'about important medication alerts.',
                ),
              ],
            ),
          ),

          const SizedBox(height: AppSpacing.xl),

          // Dashboard overview.
          Text('Overview', style: text.titleLarge),

          const SizedBox(height: AppSpacing.md),

          // Live linking statistics.
          Row(
            children: [
              Expanded(
                child: _OverviewCard(
                  title: 'Linked Patients',
                  icon: Icons.people_outline,
                  value: linkedPatients,
                ),
              ),

              const SizedBox(width: AppSpacing.md),

              Expanded(
                child: _OverviewCard(
                  title: 'Pending Requests',
                  icon: Icons.pending_actions_outlined,
                  value: pendingRequests,
                ),
              ),
            ],
          ),

          const SizedBox(height: AppSpacing.md),

          // Medication statistics.
          // These will be connected in later modules.
          const Row(
            children: [
              Expanded(
                child: _OverviewCard(
                  title: 'Missed Doses',
                  icon: Icons.medication_outlined,
                ),
              ),

              SizedBox(width: AppSpacing.md),

              Expanded(
                child: _OverviewCard(
                  title: 'Active Alerts',
                  icon: Icons.notifications_active_outlined,
                ),
              ),
            ],
          ),

          const SizedBox(height: AppSpacing.sm),

          // Dashboard loading and error information.
          if (summaryState.hasError)
            Text(
              'Unable to load linking statistics. '
              'Please refresh the dashboard.',
              style: text.bodySmall?.copyWith(color: scheme.error),
            )
          else if (summaryState.isLoading)
            Text('Loading patient linking statistics...', style: text.bodySmall)
          else if (summary == null)
            Text(
              'Live linking statistics are unavailable.',
              style: text.bodySmall,
            )
          else
            Text(
              'Patient linking statistics are retrieved '
              'from your account. Medication alerts and '
              'missed doses will be connected later.',
              style: text.bodySmall,
            ),

          const SizedBox(height: AppSpacing.xl),

          // Patient management.
          AppCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('My Patients', style: text.titleLarge),

                const SizedBox(height: AppSpacing.lg),

                Center(
                  child: Icon(
                    Icons.people_outline,
                    size: 56,
                    color: scheme.primary,
                  ),
                ),

                const SizedBox(height: AppSpacing.md),

                Center(
                  child: Text('Patient management', style: text.titleMedium),
                ),

                const SizedBox(height: AppSpacing.sm),

                const Center(
                  child: Text(
                    'View and manage your linked patients.',
                    textAlign: TextAlign.center,
                  ),
                ),

                const SizedBox(height: AppSpacing.lg),

                AppButton(
                  label: 'Manage Patients',
                  icon: Icons.people_outline,
                  onPressed: () {
                    context.go(Routes.caregiverPatients);
                  },
                ),
              ],
            ),
          ),

          const SizedBox(height: AppSpacing.xl),

          // Alerts section.
          AppCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('Medication Alerts', style: text.titleLarge),

                const SizedBox(height: AppSpacing.md),

                const Text(
                  'Monitor medication reminders and '
                  'important alerts for your linked patients.',
                ),

                const SizedBox(height: AppSpacing.lg),

                AppButton(
                  label: 'View Alerts',
                  icon: Icons.notifications_outlined,
                  variant: AppButtonVariant.secondary,
                  onPressed: () {
                    context.go(Routes.caregiverAlerts);
                  },
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

// Reusable dashboard statistics card.
class _OverviewCard extends StatelessWidget {
  const _OverviewCard({
    required this.title,
    required this.icon,
    this.value = '—',
  });

  final String title;
  final IconData icon;
  final String value;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final scheme = Theme.of(context).colorScheme;

    return AppCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, size: 28, color: scheme.primary),

          const SizedBox(height: AppSpacing.md),

          Text(value, style: text.headlineMedium),

          const SizedBox(height: AppSpacing.sm),

          Text(title, style: text.bodyMedium),
        ],
      ),
    );
  }
}
