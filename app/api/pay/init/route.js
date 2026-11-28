import { NextResponse } from 'next/server';
import { getItem } from '../../../../lib/catalog';
import { paystack, paystackReady } from '../../../../lib/paystack';
import { ONLINE_PAYMENTS } from '../../../../lib/pricing';

export async function POST(req) {
  if (!ONLINE_PAYMENTS || !paystackReady()) return NextResponse.json({ error: 'not_configured' }, { status: 503 });
  const body = await req.json().catch(() => ({}));
  const item = getItem(body.id);
  const email = String(body.email || '').trim().toLowerCase();
  if (!item) return NextResponse.json({ error: 'unknown_item' }, { status: 400 });
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) || email.length > 120) return NextResponse.json({ error: 'bad_email' }, { status: 400 });

  // A polished-CV purchase is tied to one specific CV (its SHA-256) and the chosen format.
  const extra = {};
  if (item.kind === 'cvpolish') {
    if (!/^[a-f0-9]{64}$/.test(String(body.cvHash || '')) || !['pdf', 'docx'].includes(body.format)) return NextResponse.json({ error: 'bad_cv' }, { status: 400 });
    extra.cv_hash = body.cvHash; extra.format = body.format;
  }
  const origin = new URL(req.url).origin;
  const { ok, json } = await paystack('/transaction/initialize', {
    method: 'POST',
    body: JSON.stringify({
      email,
      amount: item.kes * 100, // KES, in cents
      currency: 'KES',
      callback_url: `${origin}/pay/success`,
      metadata: {
        item_id: item.id,
        ...extra,
        custom_fields: [{ display_name: 'Item', variable_name: 'item', value: item.name }],
      },
    }),
  });
  if (!ok) return NextResponse.json({ error: 'paystack_error', message: String(json.message || '').slice(0, 200) }, { status: 502 });
  return NextResponse.json({ url: json.data.authorization_url });
}
