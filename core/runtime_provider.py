"""
The RuntimeProvider module is responsible executing the game using the appropriate
runtime configuration. It manages the merging of global and game-specific settings,
as well as feature-specific customizations to build a comprehensive runtime environment.
"""

import json
from typing import final

from defaults import LOG_STAGE_STARTED
from model import (
    ConfigurationDictionary,
    GameInfo,
    RuntimeConfiguration,
    SteamEnvironmentData,
)

from .config_storage import ConfigStorage
from .feature_provider import FeatureAction, FeatureProvider
from .log_storage import LogFactory

EMPTY = "(not provided)"


@final
class RuntimeProvider:
    """
    The RuntimeProvider is responsible for managing the runtime configuration and operations.

    This class initializes and builds the runtime configuration by merging global
    and game-specific settings, as well as feature-specific customizations. It also
    manages the execution of the runtime environment using the built configuration.

    Attributes:
        configuration (dict): The merged runtime configuration containing global,
            game-specific, and feature-specific settings.
        runtime_configuration (RuntimeConfiguration | None): The active runtime
            configuration used for executing the environment. Defaults to None.
        features (list[FeatureProvider]): A list of feature providers that contribute
            to building the runtime configuration.
    """

    def __init__(
        self,
        game_command: list[str],
        dry_run: bool,
        features: list[FeatureProvider],
        config_storage: ConfigStorage,
    ):
        self.logger = LogFactory.singleton().get_logger(self.__class__.__name__)
        self.configuration: ConfigurationDictionary = {}
        self.features = features
        self.config_storage = config_storage
        self.runtime_configuration = RuntimeConfiguration(
            game_command,
            GameInfo.empty(),
            SteamEnvironmentData.empty(),
            dry_run=dry_run,
        )
        self.last_applied_configuration: ConfigurationDictionary = {}
        self.configuration_errors: list[str] = []

    def build_configuration(self, pre_apply_configuration: bool = False):
        """
        Builds the runtime configuration by merging global and game-specific configurations,
        and applies feature-specific customizations.

        The method performs the following steps:
        - Reads global and game-specific configurations.
        - Merges the configurations.
        - Builds the feature configurations by calling `build_configuration` on each feature.

        Raises:
            RuntimeError: If any critical configuration step fails.
        """
        self.logger.info(LOG_STAGE_STARTED.format("Build Configuration Stage."))
        # Fills any missing configuration with defaults from features
        for feature in self.features:
            self.configuration = feature.build_configuration(
                self.configuration,
                self.runtime_configuration,
            )
        # Override configuration if needed
        for feature in self.features:
            self.configuration = feature.override_configuration(
                self.configuration,
                self.runtime_configuration,
            )
        if pre_apply_configuration:
            self.logger.info(
                LOG_STAGE_STARTED.format("Pre-Applying Configuration Stage.")
            )
            errors = self.validate_configuration()
            if errors:
                self.logger.warning(
                    "Configuration has %d error(s), the game will fail to launch"
                    + " until they are fixed: %s",
                    len(errors),
                    "; ".join(errors),
                )

    def validate_configuration(self) -> list[str]:
        """
        Applies the current configuration to every feature without raising,
        collecting the errors reported by each failing feature.

        Returns:
            list[str]: The error messages, empty if the configuration applied cleanly.
        """
        self.__apply_feature_configurations(collect_errors=True)
        return self.configuration_errors

    def __apply_feature_configurations(self, collect_errors: bool = False):
        """
        Applies the current configuration to every feature, skipping the work
        if the configuration is identical to the one last applied.

        Args:
            collect_errors (bool): When True, errors raised by features are stored
                in `configuration_errors` instead of being propagated.
        """
        # Compare with last applied configuration to avoid re-applying
        if json.dumps(self.last_applied_configuration, sort_keys=True) == json.dumps(
            self.configuration, sort_keys=True
        ):
            self.logger.info(
                "No configuration changes detected, skipping re-application."
            )
            return

        self.runtime_configuration.reset()
        self.configuration_errors = []
        for feature in self.features:
            try:
                _ = feature.try_apply_configuration(
                    self.configuration, self.runtime_configuration
                )
            except RuntimeError as e:
                if not collect_errors:
                    raise
                message = str(e)
                if e.__cause__ is not None:
                    message += f": {e.__cause__}"
                self.configuration_errors.append(message)
        # A failed configuration is not marked as applied, so it is retried on run
        if self.configuration_errors:
            return
        self.last_applied_configuration = self.configuration.copy()

    def run(self, run_with_trainers: bool = True):
        """
        Executes the runtime environment using the provided configuration and optional trainers.

        This method applies the prepared runtime configuration to the environment,
        executing all enabled features within the pipeline. It provides an option to
        include or exclude trainers during the runtime execution.

        Args:
            run_with_trainers (bool): A flag indicating whether trainers should be
                executed as part of the runtime environment. Defaults to True.
        """
        self.logger.info(LOG_STAGE_STARTED.format("Apply Configuration Stage."))
        # Apply configurations to runtime
        self.__apply_feature_configurations()
        self.runtime_configuration.execute_trainers = run_with_trainers

        self.logger.info(LOG_STAGE_STARTED.format("Before Execution Stage."))
        for feature in self.features:
            feature.before_execution(self.configuration, self.runtime_configuration)

        self.logger.info(LOG_STAGE_STARTED.format("Pipeline Execution Stage."))
        for feature in self.features:
            feature.execute_in_pipeline(self.configuration, self.runtime_configuration)

        self.logger.info(LOG_STAGE_STARTED.format("Wait for completion Stage."))
        for feature in self.features:
            feature.wait_for_completion(self.configuration, self.runtime_configuration)

        self.logger.info(LOG_STAGE_STARTED.format("After Execution Stage."))
        for feature in self.features:
            feature.after_execution(self.configuration, self.runtime_configuration)

    def run_action(self, action: FeatureAction):
        """
        Executes a specific feature action using the current runtime configuration.

        This method first builds the runtime configuration, applies necessary
        feature configurations, and then executes the provided action within the
        runtime environment. The action being executed is logged for tracking.

        Args:
            action (FeatureAction): The specific feature action to execute, which
                defines its own behavior within the runtime environment.

        Logs:
            - Logs the execution stage and the status of the action being executed.
        """
        self.__apply_feature_configurations()
        self.logger.info(LOG_STAGE_STARTED.format(f"Executing Action: {action.name}"))
        action.action(self.configuration, self.runtime_configuration)
        self.logger.info("Action '%s' executed successfully.", action.name)

    def get_available_actions(self) -> list[FeatureAction]:
        """
        Lists all available actions provided by the feature providers.

        This method iterates through the list of feature providers and collects
        their available actions into a single list.

        Returns:
            list[FeatureProvider]: A list of all available feature providers.
        """
        available_actions: list[FeatureAction] = []
        for feature in self.features:
            available_actions.extend(feature.actions)
        return available_actions
