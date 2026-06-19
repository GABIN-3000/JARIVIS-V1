# Discord Bot OMEGA - J.A.R.V.I.S.

const { Client, GatewayIntentBits, Collection, EmbedBuilder } = require('discord.js');
const http = require('http');
require('dotenv').config({ path: require('path').join(__dirname, '../../.env') });

const JARVIS_API = process.env.JARVIS_API_URL || 'http://localhost:8000';

const client = new Client({
  intents: [
    GatewayIntentBits.Guilds,
    GatewayIntentBits.GuildMessages,
    GatewayIntentBits.MessageContent,
    GatewayIntentBits.DirectMessages,
  ],
});

client.commands = new Collection();

function apiRequest(path, method = 'GET', body = null) {
  return new Promise((resolve, reject) => {
    const url = new URL(path, JARVIS_API);
    const opts = { hostname: url.hostname, port: url.port, path: url.pathname, method, headers: { 'Content-Type': 'application/json' } };
    const req = http.request(opts, (res) => {
      let data = '';
      res.on('data', (c) => (data += c));
      res.on('end', () => {
        try { resolve(JSON.parse(data)); } catch { resolve({ raw: data }); }
      });
    });
    req.on('error', reject);
    if (body) req.write(JSON.stringify(body));
    req.end();
  });
}

client.once('ready', () => {
  console.log(`✅ Discord Bot OMEGA connecté: ${client.user.tag}`);
  client.user.setActivity('OMEGA Protocol 🛡️', { type: 3 });
});

client.on('messageCreate', async (message) => {
  if (message.author.bot) return;

  const prefix = process.env.DISCORD_PREFIX || '!';
  if (!message.content.startsWith(prefix)) return;

  const args = message.content.slice(prefix.length).trim().split(/ +/);
  const command = args.shift().toLowerCase();

  const embed = (title, desc, color = 0x00d4ff) =>
    new EmbedBuilder().setTitle(title).setDescription(desc).setColor(color).setTimestamp();

  try {
    switch (command) {
      case 'ping':
        await message.reply(`🏓 Pong! ${client.ws.ping}ms`);
        break;

      case 'status': {
        const status = await apiRequest('/api/omega/status');
        const subs = Object.keys(status.subsystems || {}).length;
        await message.reply({
          embeds: [embed('🤖 JARVIS OMEGA Status', `**Version:** ${status.version}\n**Features:** ${status.features}\n**Sous-systèmes:** ${subs}\n**État:** ${status.status}`, 0x22c55e)],
        });
        break;
      }

      case 'arm': {
        const r = await apiRequest('/api/omega/sentinel/arm', 'POST', {});
        await message.reply({ embeds: [embed('🛡️ Alarme ARMÉE', 'SENTINEL activé.', 0xff6b35)] });
        break;
      }

      case 'disarm': {
        const code = args[0] || '0000';
        const r = await apiRequest('/api/omega/sentinel/disarm', 'POST', { code });
        const ok = r.payload?.success;
        await message.reply({ embeds: [embed(ok ? '🔓 Désarmé' : '❌ Code incorrect', ok ? 'Alarme désactivée.' : 'Accès refusé.', ok ? 0x22c55e : 0xef4444)] });
        break;
      }

      case 'security': {
        const r = await apiRequest('/api/omega/sentinel/score', 'POST', {});
        const score = r.payload?.score ?? '?';
        const recs = (r.payload?.recommendations || []).join('\n• ') || 'Aucune';
        await message.reply({ embeds: [embed(`🛡️ Score Sécurité: ${score}/100`, `**Recommandations:**\n• ${recs}`)] });
        break;
      }

      case 'energy': {
        const r = await apiRequest('/api/omega/powergrid/report');
        const bill = r.bill?.payload?.predicted_eur ?? '?';
        await message.reply({ embeds: [embed('⚡ POWERGRID', `Facture estimée: **${bill}€** ce mois`)] });
        break;
      }

      case 'scene': {
        const scene = args[0] || 'cinema';
        await apiRequest(`/api/omega/homemind/scene/${scene}`, 'POST', {});
        await message.reply({ embeds: [embed('🏠 Scène activée', `Scène **${scene}** lancée via HOMEMIND.`)] });
        break;
      }

      case 'briefing': {
        const r = await apiRequest('/api/omega/ai/briefing');
        await message.reply({ embeds: [embed('☀️ Briefing Matinal', r.briefing || 'Indisponible')] });
        break;
      }

      case 'panic':
      case 'coderouge': {
        await apiRequest('/api/omega/sentinel/panic', 'POST', { phrase: 'JARVIS code rouge' });
        await message.reply({ embeds: [embed('🚨 CODE ROUGE', 'Protocole d\'urgence activé!', 0xef4444)] });
        break;
      }

      case 'features': {
        const r = await apiRequest('/api/omega/features');
        await message.reply({ embeds: [embed('📦 Features OMEGA', `${r.count} fonctionnalités actives.\nVoir dashboard pour la liste complète.`)] });
        break;
      }

      case 'doctor': {
        const r = await apiRequest('/api/omega/doctor');
        const checks = (r.payload?.checks || []).map((c) => `${c.ok ? '✅' : '❌'} ${c.name}`).join('\n');
        await message.reply({ embeds: [embed('🩺 Diagnostic JARVIS', checks || 'Système nominal')] });
        break;
      }

      case 'help':
        await message.reply({
          embeds: [embed('📖 Commandes OMEGA', [
            '`!status` — État système',
            '`!arm` / `!disarm [code]` — Alarme',
            '`!security` — Score sécurité',
            '`!energy` — Rapport énergie',
            '`!scene [cinema|wake|work|party]` — Scènes',
            '`!briefing` — Briefing IA',
            '`!panic` — Code rouge',
            '`!features` — Liste features',
            '`!doctor` — Diagnostic',
          ].join('\n'))],
        });
        break;

      default:
        const ai = await apiRequest('/api/omega/ai/chat', 'POST', { message: message.content.slice(prefix.length) });
        await message.reply(ai.response || '❌ Commande inconnue. `!help`');
    }
  } catch (err) {
    await message.reply({ embeds: [embed('⚠️ JARVIS hors ligne', 'Démarrez START_JARVIS.bat puis réessayez.', 0xff6b35)] });
  }
});

if (!process.env.DISCORD_TOKEN) {
  console.log('⚠️  DISCORD_TOKEN non configuré — bot en attente.');
  console.log('   Configurez .env puis relancez.');
} else {
  client.login(process.env.DISCORD_TOKEN);
}

module.exports = client;
