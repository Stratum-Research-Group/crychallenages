import Mathlib.LinearAlgebra.Lagrange
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.Fintype.Card
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Abel
import Mathlib.Tactic.NormNum
import Mathlib.Data.Real.Basic

/-!
# One-time pad perfect secrecy (uniform key) and general Shamir threshold facts

No custom axioms. No `sorry`. Standard Lean foundations only
(see the #print axioms audit at the bottom).

Part A: Shannon perfect secrecy for the one-time pad over any finite additive
group G, with the key drawn uniformly. This is DERIVED, not assumed:
  P(C=c | M=m) = 1/|G| for every m, c, and
  P(M=m | C=c) = P(M=m) for every prior on messages.

Part B: general (k,n) Shamir over a field F:
  (B1) any two polynomials of degree < k agreeing on k distinct points are equal
       (so k shares determine the secret uniquely);
  (B2) k-1 shares at distinct nonzero points are consistent with EVERY secret
       (existence of a degree < k polynomial through any secret).
  Not proved here: that the number of consistent polynomials is the same for
  every secret (full uniformity count). B2 is existence, B1 is uniqueness.
-/

open Finset

namespace OTP

variable {G : Type*} [AddCommGroup G] [Fintype G] [DecidableEq G]

/-- Probability, over a uniform key K, that `m + K = c`. -/
noncomputable def keyProb (m c : G) : ℝ :=
  ((univ.filter (fun k : G => m + k = c)).card : ℝ) / (Fintype.card G : ℝ)

lemma filter_eq_singleton (m c : G) :
    univ.filter (fun k : G => m + k = c) = {c - m} := by
  ext k
  simp only [mem_filter, mem_univ, true_and, mem_singleton]
  constructor
  · intro h; rw [← h]; abel
  · intro h; rw [h]; abel

/-- For each message and ciphertext exactly one key works. -/
theorem otp_unique_key (m c : G) :
    (univ.filter (fun k : G => m + k = c)).card = 1 := by
  rw [filter_eq_singleton]; simp

/-- Core result: P(C=c | M=m) = 1/|G|, for every m and c. -/
theorem otp_cipher_given_message (m c : G) :
    keyProb m c = 1 / (Fintype.card G : ℝ) := by
  unfold keyProb
  rw [otp_unique_key]; simp

/-- Joint probability of (M=m, C=c) for message prior `μ` and uniform key. -/
noncomputable def joint (μ : G → ℝ) (m c : G) : ℝ := μ m * keyProb m c

/-- Marginal probability of ciphertext c. -/
noncomputable def cipherMarginal (μ : G → ℝ) (c : G) : ℝ := ∑ m, joint μ m c

/-- The ciphertext is uniform, whatever the message prior (which sums to 1). -/
theorem cipher_marginal_uniform (μ : G → ℝ) (hμ : ∑ m, μ m = 1) (c : G) :
    cipherMarginal μ c = 1 / (Fintype.card G : ℝ) := by
  unfold cipherMarginal joint
  simp_rw [otp_cipher_given_message]
  rw [← sum_mul, hμ]; simp

/-- Independence: P(M=m, C=c) = P(M=m) * P(C=c). -/
theorem message_cipher_independent (μ : G → ℝ) (hμ : ∑ m, μ m = 1) (m c : G) :
    joint μ m c = μ m * cipherMarginal μ c := by
  rw [cipher_marginal_uniform μ hμ, joint, otp_cipher_given_message]

/-- Shannon perfect secrecy: the posterior equals the prior (Bayes, derived). -/
theorem shannon_perfect_secrecy (μ : G → ℝ) (hμ : ∑ m, μ m = 1) (m c : G) :
    joint μ m c / cipherMarginal μ c = μ m := by
  have hpos : (0 : ℝ) < Fintype.card G := by exact_mod_cast Fintype.card_pos
  rw [message_cipher_independent μ hμ, cipher_marginal_uniform μ hμ]
  field_simp

/-- Equivalent form: any two messages give the same ciphertext distribution. -/
theorem indistinguishable (m₁ m₂ c : G) : keyProb m₁ c = keyProb m₂ c := by
  rw [otp_cipher_given_message, otp_cipher_given_message]

end OTP

namespace ShamirGeneral

open Polynomial

variable {F : Type*} [Field F]

/-- (B1) k distinct evaluation points determine a degree < k polynomial. -/
theorem unique_reconstruction (k : ℕ) (s : Finset F) (hs : s.card = k)
    (p q : F[X]) (hp : p.degree < k) (hq : q.degree < k)
    (h : ∀ x ∈ s, p.eval x = q.eval x) : p = q := by
  apply Polynomial.eq_of_degree_sub_lt_of_eval_finset_eq s
  · rw [hs]
    exact lt_of_le_of_lt (Polynomial.degree_sub_le p q) (max_lt hp hq)
  · exact h

/-- (B2) Sub-threshold shares reveal nothing about existence: for any secret `a`
and any share values on a set `T` of fewer than k distinct nonzero points, some
polynomial of degree < k has constant term `a` and matches all those shares. -/
theorem subthreshold_consistent_with_any_secret (k : ℕ) (T : Finset F)
    (hT : T.card < k) (h0 : (0 : F) ∉ T) (shares : F → F) (a : F) :
    ∃ p : F[X], p.degree < k ∧ p.eval 0 = a ∧ ∀ x ∈ T, p.eval x = shares x := by
  classical
  let r : F → F := fun x => if x = 0 then a else shares x
  refine ⟨Lagrange.interpolate (insert 0 T) (fun x => x) r, ?_, ?_, ?_⟩
  · have hc : (insert (0 : F) T).card = T.card + 1 := Finset.card_insert_of_notMem h0
    have := Lagrange.degree_interpolate_lt (s := insert (0 : F) T) (v := fun x => x) r
      (Set.injOn_id _)
    refine lt_of_lt_of_le this ?_
    rw [hc]; exact_mod_cast hT
  · have := Lagrange.eval_interpolate_at_node (s := insert (0 : F) T) (v := fun x => x) r
      (Set.injOn_id _) (Finset.mem_insert_self 0 T)
    simpa [r] using this
  · intro x hx
    have hx' : x ∈ insert (0 : F) T := Finset.mem_insert_of_mem hx
    have := Lagrange.eval_interpolate_at_node (s := insert (0 : F) T) (v := fun x => x) r
      (Set.injOn_id _) hx'
    have hne : x ≠ 0 := fun e => h0 (e ▸ hx)
    simpa [r, hne] using this

end ShamirGeneral

#print axioms OTP.otp_unique_key
#print axioms OTP.otp_cipher_given_message
#print axioms OTP.cipher_marginal_uniform
#print axioms OTP.message_cipher_independent
#print axioms OTP.shannon_perfect_secrecy
#print axioms OTP.indistinguishable
#print axioms ShamirGeneral.unique_reconstruction
#print axioms ShamirGeneral.subthreshold_consistent_with_any_secret
