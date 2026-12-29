-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 Timothy E. Herbin, Scuba Research Collective (ScubaRC)
import Lean

open Lean

namespace VerifyModuleAxioms

def targetModule : Name := `PlanetaryAMCarrierTheorems

def expectedTheorems : List Name := [
  `PlanetaryAMCarrierTheorems.sq_nonneg,
  `PlanetaryAMCarrierTheorems.sq_pos_of_ne_zero,
  `PlanetaryAMCarrierTheorems.thm1_antipodal_twin_involution_and_monopole_isolation,
  `PlanetaryAMCarrierTheorems.thm2_colocated_dual_sensor_commutator_cancellation,
  `PlanetaryAMCarrierTheorems.thm3_barometric_admittance_orthogonality_and_reduction,
  `PlanetaryAMCarrierTheorems.thm4_prem_radial_breathing_resonance_amplification,
  `PlanetaryAMCarrierTheorems.thm5_multi_epoch_stationary_carrier_vs_quake_decay,
  `PlanetaryAMCarrierTheorems.thm6_hadamard_parseval_orthogonality_and_empirical_witnesses
]

def approvedHelpers : List Name := [
  `PlanetaryAMCarrierTheorems.sigmaNS,
  `PlanetaryAMCarrierTheorems.monopoleStack,
  `PlanetaryAMCarrierTheorems.northSouthNullTwin,
  `PlanetaryAMCarrierTheorems.eastWestNullTwin,
  `PlanetaryAMCarrierTheorems.saddleNullTwin
]

/-- Exact audited compiler- and structure-generated declaration allowlist for `PlanetaryAMCarrierTheorems` under Lean v4.34.1.
    Replaces all prefix/substring heuristics (`eq_`, `match_`, `_proof_`, `_cstage`, etc.) so any
    unlisted owned declaration fails closed with `UNAPPROVED_OWNED_DECLARATION`. -/
def approvedCompilerAuto : List Name := [
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray._sizeOf_1,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray._sizeOf_inst,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.casesOn,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.ctorIdx,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.mk,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.mk._flat_ctor,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.mk.inj,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.mk.injEq,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.mk.noConfusion,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.mk.sizeOf_spec,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.nEast,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.nWest,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.noConfusion,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.noConfusionType,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.rec,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.recOn,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.sEast,
  `PlanetaryAMCarrierTheorems.PlanetaryQuadArray.sWest,
  `PlanetaryAMCarrierTheorems.instDecidableEqPlanetaryQuadArray,
  `PlanetaryAMCarrierTheorems.instDecidableEqPlanetaryQuadArray.decEq,
  `PlanetaryAMCarrierTheorems.instDecidableEqPlanetaryQuadArray.decEq._proof_1,
  `PlanetaryAMCarrierTheorems.instDecidableEqPlanetaryQuadArray.decEq._proof_2,
  `PlanetaryAMCarrierTheorems.instDecidableEqPlanetaryQuadArray.decEq._proof_3,
  `PlanetaryAMCarrierTheorems.instDecidableEqPlanetaryQuadArray.decEq._proof_4,
  `PlanetaryAMCarrierTheorems.instDecidableEqPlanetaryQuadArray.decEq._proof_5,
  `PlanetaryAMCarrierTheorems.instDecidableEqPlanetaryQuadArray.decEq.match_1,
  `PlanetaryAMCarrierTheorems.instReprPlanetaryQuadArray,
  `PlanetaryAMCarrierTheorems.instReprPlanetaryQuadArray.repr,
  `PlanetaryAMCarrierTheorems.sq_nonneg._proof_1_1,
  `PlanetaryAMCarrierTheorems.sq_nonneg._proof_1_2,
  `PlanetaryAMCarrierTheorems.sq_nonneg._proof_1_3,
  `PlanetaryAMCarrierTheorems.sq_pos_of_ne_zero._proof_1_1,
  `PlanetaryAMCarrierTheorems.sq_pos_of_ne_zero._proof_1_2,
  `PlanetaryAMCarrierTheorems.sq_pos_of_ne_zero._proof_1_3,
  `PlanetaryAMCarrierTheorems.thm1_antipodal_twin_involution_and_monopole_isolation._proof_1_1,
  `PlanetaryAMCarrierTheorems.thm1_antipodal_twin_involution_and_monopole_isolation._proof_1_10,
  `PlanetaryAMCarrierTheorems.thm1_antipodal_twin_involution_and_monopole_isolation._proof_1_11,
  `PlanetaryAMCarrierTheorems.thm1_antipodal_twin_involution_and_monopole_isolation._proof_1_2,
  `PlanetaryAMCarrierTheorems.thm1_antipodal_twin_involution_and_monopole_isolation._proof_1_3,
  `PlanetaryAMCarrierTheorems.thm1_antipodal_twin_involution_and_monopole_isolation._proof_1_4,
  `PlanetaryAMCarrierTheorems.thm1_antipodal_twin_involution_and_monopole_isolation._proof_1_5,
  `PlanetaryAMCarrierTheorems.thm1_antipodal_twin_involution_and_monopole_isolation._proof_1_6,
  `PlanetaryAMCarrierTheorems.thm1_antipodal_twin_involution_and_monopole_isolation._proof_1_7,
  `PlanetaryAMCarrierTheorems.thm1_antipodal_twin_involution_and_monopole_isolation._proof_1_8,
  `PlanetaryAMCarrierTheorems.thm1_antipodal_twin_involution_and_monopole_isolation._proof_1_9,
  `PlanetaryAMCarrierTheorems.thm2_colocated_dual_sensor_commutator_cancellation._proof_1_1,
  `PlanetaryAMCarrierTheorems.thm3_barometric_admittance_orthogonality_and_reduction._proof_1_1,
  `PlanetaryAMCarrierTheorems.thm3_barometric_admittance_orthogonality_and_reduction._proof_1_2,
  `PlanetaryAMCarrierTheorems.thm4_prem_radial_breathing_resonance_amplification._proof_1_1,
  `PlanetaryAMCarrierTheorems.thm4_prem_radial_breathing_resonance_amplification._proof_1_2,
  `PlanetaryAMCarrierTheorems.thm4_prem_radial_breathing_resonance_amplification._proof_1_3,
  `PlanetaryAMCarrierTheorems.thm4_prem_radial_breathing_resonance_amplification._proof_1_4,
  `PlanetaryAMCarrierTheorems.thm4_prem_radial_breathing_resonance_amplification._proof_1_5,
  `PlanetaryAMCarrierTheorems.thm5_multi_epoch_stationary_carrier_vs_quake_decay._proof_1_1,
  `PlanetaryAMCarrierTheorems.thm5_multi_epoch_stationary_carrier_vs_quake_decay._proof_1_2,
  `PlanetaryAMCarrierTheorems.thm6_hadamard_parseval_orthogonality_and_empirical_witnesses._proof_1_1,
  `PlanetaryAMCarrierTheorems.thm6_hadamard_parseval_orthogonality_and_empirical_witnesses._proof_1_2
]

def allowedAxioms : List Name := [`propext, `Classical.choice, `Quot.sound]

abbrev EnvM := ReaderT Environment Id
instance : MonadEnv EnvM where
  getEnv := read
  modifyEnv _ := pure ()

def failClosed (code : String) (msg : String) : IO α := do
  IO.eprintln s!"VERIFY_AXIOMS_FAIL [{code}]: {msg}"
  IO.Process.exit 1

def isCoreModule (m : Name) : Bool :=
  m == `Init || m.getRoot == `Init || m == `Std || m.getRoot == `Std

def isUnsafeCi : ConstantInfo → Bool
  | .defnInfo v   => v.safety == .unsafe
  | .opaqueInfo v => v.isUnsafe
  | _             => false

def hasForbiddenComp (n : Name) : Bool :=
  n.components.any fun c =>
    let s := c.toString
    s.startsWith "_native" || s.endsWith "_native"

def checkNoDuplicates (label : String) (xs : List Name) : IO NameSet := do
  let mut s : NameSet := {}
  for x in xs do
    if s.contains x then
      failClosed "DUPLICATE_ALLOWLIST_ENTRY" s!"Duplicate entry '{x}' in {label}"
    s := s.insert x
  return s

def dagAudit (env : Environment) (root : Name) : IO NameSet := do
  let mut vis : NameSet := {}
  let mut q : List Name := [root]
  let mut axs : NameSet := {}
  while !q.isEmpty do
    match q with
    | [] => break
    | c :: rest =>
      q := rest
      if !vis.contains c then
        vis := vis.insert c
        let some ci := env.find? c
          | failClosed "UNRESOLVED_CONSTANT" s!"Referenced constant '{c}' missing in environment"
        if isUnsafeCi ci then
          failClosed "UNSAFE_CONSTANT" s!"Unsafe declaration '{c}' reachable in kernel DAG"
        if hasForbiddenComp c || c == `sorryAx || c == `Lean.ofReduceBool || c == `Lean.trustCompiler then
          failClosed "COMPILER_TRUST_OR_SORRY_AXIOM" s!"Forbidden constant/axiom '{c}' reachable in DAG"
        let ownerMod? := (env.getModuleIdxFor? c).bind fun idx => env.header.moduleNames[idx.toNat]?
        let inCore := match ownerMod? with | some m => isCoreModule m | none => false
        if !inCore then
          if isExtern env c then
            failClosed "EXTERN_REDIRECT" s!"@[extern] forbidden on non-core declaration '{c}'"
          if let some tgt := Compiler.getImplementedBy? env c then
            failClosed "IMPLEMENTED_BY_REDIRECT" s!"@[implemented_by {tgt}] forbidden on '{c}'"
        else if let some tgt := Compiler.getImplementedBy? env c then
          let tgtMod? := (env.getModuleIdxFor? tgt).bind fun idx => env.header.moduleNames[idx.toNat]?
          if !(match tgtMod? with | some m => isCoreModule m | none => false) then
            failClosed "CORE_REDIRECT_TO_NONCORE" s!"Core '{c}' redirected to non-core '{tgt}'"
        if let .axiomInfo _ := ci then
          if !allowedAxioms.contains c then
            failClosed "DISALLOWED_AXIOM" s!"Disallowed axiom '{c}' reachable in DAG"
          axs := axs.insert c
        for u in ci.getUsedConstantsAsSet.toList do
          if !vis.contains u then
            q := u :: q
  return axs

def runAudit : IO Unit := do
  let thmSet ← checkNoDuplicates "expectedTheorems" expectedTheorems
  let hlpSet ← checkNoDuplicates "approvedHelpers" approvedHelpers
  let autoSet ← checkNoDuplicates "approvedCompilerAuto" approvedCompilerAuto
  for x in expectedTheorems do
    if hlpSet.contains x || autoSet.contains x then
      failClosed "ALLOWLIST_PARTITION_OVERLAP" s!"'{x}' appears in multiple allowlist partitions"
  for x in approvedHelpers do
    if autoSet.contains x then
      failClosed "ALLOWLIST_PARTITION_OVERLAP" s!"'{x}' appears in multiple allowlist partitions"

  initSearchPath (← findSysroot)
  let env ← importModules #[{ module := targetModule }] {} (trustLevel := 0)
  for m in env.header.moduleNames.toList do
    if m != targetModule && !isCoreModule m then
      failClosed "UNAPPROVED_IMPORT" s!"Unapproved external module import '{m}'"
  let some modIdx := env.getModuleIdx? targetModule
    | failClosed "MISSING_TARGET_MODULE" s!"Module '{targetModule}' not found in environment"

  let mut ownedAll : List (Name × ConstantInfo) := []
  for (n, ci) in env.constants.map₁.toList do
    if env.getModuleIdxFor? n == some modIdx then ownedAll := (n, ci) :: ownedAll
  for (n, ci) in env.constants.map₂.toList do
    if env.getModuleIdxFor? n == some modIdx then ownedAll := (n, ci) :: ownedAll

  -- 1. Reject owned custom axioms, opaques, and quotients immediately:
  for (n, ci) in ownedAll do
    match ci with
    | .axiomInfo _  => failClosed "CUSTOM_AXIOM" s!"Owned custom axiom '{n}' is forbidden"
    | .opaqueInfo _ => failClosed "OPAQUE_DECL" s!"Owned opaque declaration '{n}' is forbidden"
    | .quotInfo _   => failClosed "QUOT_DECL" s!"Unexpected owned quotInfo '{n}'"
    | _ => pure ()

  -- 2. Full dual collectAxioms + iterative kernel DAG audit across 100% of owned constants:
  let mut unionAxioms : NameSet := {}
  for (n, _) in ownedAll do
    let caArr := ((collectAxioms (m := EnvM) n).run env).toList
    for a in caArr do
      if !allowedAxioms.contains a then
        failClosed "DISALLOWED_AXIOM" s!"Constant '{n}' depends on disallowed axiom '{a}'"
    let dagSet ← dagAudit env n
    let caSorted := (caArr.foldl (fun s x => s.insert x) ({} : NameSet)).toList.mergeSort (·.toString < ·.toString)
    let dagSorted := dagSet.toList.mergeSort (·.toString < ·.toString)
    if caSorted != dagSorted then
      failClosed "COLLECT_VS_DAG_MISMATCH" s!"Axiom mismatch on '{n}': collectAxioms={caSorted} vs dag={dagSorted}"
    for a in dagSorted do
      unionAxioms := unionAxioms.insert a

  -- 3. Check all expected roots & approved helpers exist with exact ConstantInfo sorts:
  for exp in expectedTheorems do
    match env.find? exp with
    | some (.thmInfo _) =>
      if env.getModuleIdxFor? exp != some modIdx then
        failClosed "MISSING_EXPECTED_ROOT" s!"Expected theorem '{exp}' is not owned by {targetModule}"
    | _ => failClosed "MISSING_EXPECTED_ROOT" s!"Expected root theorem '{exp}' missing or non-theorem"

  for h in approvedHelpers do
    match env.find? h with
    | some (.defnInfo _) =>
      if env.getModuleIdxFor? h != some modIdx then
        failClosed "MISSING_APPROVED_HELPER" s!"Approved helper '{h}' not owned by {targetModule}"
    | _ => failClosed "MISSING_APPROVED_HELPER" s!"Approved helper '{h}' missing or non-definition"

  -- 4. Enforce exact 3-way partition on every owned constant (no prefix/auto-name exemptions):
  let ownedSorted := ownedAll.mergeSort (fun a b => a.1.toString < b.1.toString)
  for (n, _) in ownedSorted do
    if !(thmSet.contains n || hlpSet.contains n || autoSet.contains n) then
      failClosed "UNAPPROVED_OWNED_DECLARATION" s!"Unapproved owned declaration '{n}' in {targetModule}"

  for a in approvedCompilerAuto do
    match env.find? a with
    | some _ =>
      if env.getModuleIdxFor? a != some modIdx then
        failClosed "MISSING_APPROVED_COMPILER_AUTO" s!"Approved auto constant '{a}' not owned by {targetModule}"
    | none =>
      failClosed "MISSING_APPROVED_COMPILER_AUTO" s!"Approved auto constant '{a}' missing from {targetModule}"

  let expectedTotal := expectedTheorems.length + approvedHelpers.length + approvedCompilerAuto.length
  if ownedAll.length != expectedTotal then
    failClosed "OWNED_COUNT_MISMATCH" s!"Owned count {ownedAll.length} != partition sum {expectedTotal}"

  let axList := unionAxioms.toList.mergeSort (·.toString < ·.toString)
  IO.println s!"AUDIT_OK module={targetModule} expected_theorems={expectedTheorems.length} owned_theorems={expectedTheorems.length} approved_helpers={approvedHelpers.length} approved_compiler_auto={approvedCompilerAuto.length} total_owned={ownedAll.length} axioms={axList}"

end VerifyModuleAxioms

def main : IO Unit := VerifyModuleAxioms.runAudit
