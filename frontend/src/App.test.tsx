import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from './App.tsx'

const CSV = [
  'Début,Fin,Titre,Lieu,Lien,Description',
  '2026-10-02 19:00,2026-10-02 22:00,Soirée cinéma,Salle A,https://ex.ca,Pizza et film',
  '2026-10-01,,Portes ouvertes,,,',
  '2026-10-08,,Un,,,',
  '2026-10-08,,Deux,,,',
  '2026-10-08,,Trois,,,',
  '2026-10-08,,Quatre,,,',
].join('\n')

function servir(reponse: Response) {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(reponse))
}

function jour(numero: number) {
  return screen.getAllByRole('button').find(
    (bouton) =>
      !bouton.classList.contains('hors-mois') &&
      bouton.querySelector('.numero')?.textContent === `${numero}`,
  )!
}

describe('App', () => {
  beforeEach(() => {
    vi.useFakeTimers({ toFake: ['Date'] })
    vi.setSystemTime(new Date(2026, 9, 15))
  })

  afterEach(() => {
    vi.useRealTimers()
    vi.unstubAllGlobals()
  })

  it('affiche les événements du tableur dans la grille', async () => {
    servir(new Response(CSV))
    render(<App />)
    expect(await screen.findByText('Soirée cinéma')).toBeInTheDocument()
  })

  it('affiche une erreur quand le tableur est inaccessible', async () => {
    vi.spyOn(console, 'error').mockImplementation(() => {})
    servir(new Response('boom', { status: 500 }))
    render(<App />)
    expect(
      await screen.findByText('Impossible de charger le calendrier.'),
    ).toBeInTheDocument()
  })

  it('résume les événements au-delà de trois par jour', async () => {
    servir(new Response(CSV))
    render(<App />)
    expect(await screen.findByText('+1')).toBeInTheDocument()
  })

  it('montre les détails du jour choisi', async () => {
    servir(new Response(CSV))
    render(<App />)
    await screen.findByText('Soirée cinéma')
    await userEvent.click(jour(2))
    const details = screen.getByRole('complementary')
    expect(details).toHaveTextContent('19 h 00 – 22 h 00')
    expect(details).toHaveTextContent('Salle A')
    expect(details).toHaveTextContent('Pizza et film')
    expect(screen.getByRole('link', { name: 'Plus de détails' })).toHaveAttribute(
      'href',
      'https://ex.ca',
    )
  })

  it('indique un événement sans heure comme toute la journée', async () => {
    servir(new Response(CSV))
    render(<App />)
    await screen.findByText('Portes ouvertes')
    await userEvent.click(jour(1))
    expect(screen.getByRole('complementary')).toHaveTextContent(
      'Toute la journée',
    )
  })

  it('indique un jour sans événement', async () => {
    servir(new Response(CSV))
    render(<App />)
    await screen.findByText('Soirée cinéma')
    await userEvent.click(jour(20))
    expect(screen.getByText('Aucun événement.')).toBeInTheDocument()
  })

  it('passe au mois suivant et ferme les détails', async () => {
    servir(new Response(CSV))
    render(<App />)
    await screen.findByText('Soirée cinéma')
    await userEvent.click(jour(20))
    await userEvent.click(screen.getByRole('button', { name: 'Mois suivant' }))
    expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent(
      'novembre 2026',
    )
    expect(screen.queryByRole('complementary')).not.toBeInTheDocument()
  })

  it('revient au mois précédent', async () => {
    servir(new Response(CSV))
    render(<App />)
    await userEvent.click(screen.getByRole('button', { name: 'Mois précédent' }))
    expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent(
      'septembre 2026',
    )
  })
})
