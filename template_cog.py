import logging

from discord import app_commands
from discord.ext import commands

import backend_utils as bu
import discord_utils as du
from discord_client import LotrBot


class LotrCog(commands.Cog):
    """
    The super class all cogs for this bot have to inherit from
    """

    def __init__(self, bot):
        self.bot: LotrBot
        self.dc_settings_cache: dict
        self.dc_settings_options: dict
        self.options: dict
        self.tokens: dict
        self.caches: dict
        self.caches_locations: dict
        self.assets: dict
        self.logger: logging.Logger

        self.bot: LotrBot = bot
        self.dc_settings_cache, self.dc_settings_options = (bot.caches['discord_settings'], bot.options['discord']['settings'])
        self.options = self.bot.load_config_for_cog(self.__cog_name__)
        self.tokens, self.caches, self.caches_locations, self.assets = self.bot.load_files_for_context(self.options,
                                                                                                       self.__cog_name__)
        self.bot.save_functions[self.__cog_name__] = self.save_caches
        self.logger = logging.getLogger(__name__)
        self.logger.level = logging.INFO

    def save_caches(self):
        bu.save_caches(self.caches, self.caches_locations, self.logger, self.__cog_name__)

    async def cog_app_command_error(self, interaction, error):
        while isinstance(error, (app_commands.CommandInvokeError, commands.CommandInvokeError)):
            error = error.original

        if isinstance(error, (app_commands.CommandOnCooldown, commands.CommandOnCooldown)):
            minutes, secs = divmod(error.retry_after, 60)
            hours, minutes = divmod(minutes, 60)
            if not hours and not minutes:
                message = f'You must wait {round(secs)} seconds to use this command!'
            elif not hours:
                message = f'You must wait {round(minutes)} minutes and {round(secs)} seconds to use this command!'
            else:
                message = f'You must wait {round(hours)} hours, {round(minutes)} minutes and {round(secs)} seconds to use this command!'
        elif isinstance(error, du.CategoryNotAllowed):
            message = f'{self.bot.options["discord"]["indicators"][0]} The category `{error.category}` is disabled in this context.'
        elif isinstance(error, du.ChannelBusy):
            message = f'{self.bot.options["discord"]["indicators"][0]} This channel is currently busy. Try again when no event is currently taking place.'
        elif isinstance(error, (app_commands.MissingPermissions, commands.MissingPermissions, commands.NotOwner)):
            message = '*\'You cannot wield it. None of us can.\'* ~Aragorn\nYou lack permission to use this command!'
        elif isinstance(error, (app_commands.CheckFailure, commands.CheckFailure)):
            message = f'{self.bot.options["discord"]["indicators"][0]} An internal error occurred while parsing this command. Please contact the developer.'
            self.logger.warning('unknown app command CheckFailure occurred, type is: %s', type(error))
        else:
            raise error

        if interaction.response.is_done():
            await interaction.followup.send(message, ephemeral=True)
        else:
            await interaction.response.send_message(message, ephemeral=True)
