# Discord Bot - J.A.R.V.I.S.

const { Client, GatewayIntentBits, Collection } = require('discord.js');
require('dotenv').config();

const client = new Client({
  intents: [
    GatewayIntentBits.Guilds,
    GatewayIntentBits.GuildMessages,
    GatewayIntentBits.MessageContent,
    GatewayIntentBits.DirectMessages
  ]
});

client.commands = new Collection();
client.cooldowns = new Collection();

// Event: Bot is ready
client.once('ready', () => {
  console.log(`✅ Discord Bot logged in as ${client.user.tag}`);
  console.log(`📊 Serving ${client.guilds.cache.size} guilds`);
  client.user.setActivity('J.A.R.V.I.S. Running 🤖', { type: 'PLAYING' });
});

// Event: Message received
client.on('messageCreate', async (message) => {
  if (message.author.bot) return;

  const prefix = process.env.DISCORD_PREFIX || '!';
  if (!message.content.startsWith(prefix)) return;

  const args = message.content.slice(prefix.length).trim().split(/ +/);
  const command = args.shift().toLowerCase();

  console.log(`📨 Command: ${command} from ${message.author.tag}`);

  // Command handling
  switch(command) {
    case 'ping':
      message.reply(`🏓 Pong! ${client.ws.ping}ms`);
      break;
    case 'status':
      message.reply('🤖 J.A.R.V.I.S. is running smoothly!');
      break;
    case 'help':
      message.reply('📖 Commands: `!ping`, `!status`, `!help`');
      break;
    default:
      message.reply('❌ Unknown command. Use `!help` for commands.');
  }
});

// Login
client.login(process.env.DISCORD_TOKEN);