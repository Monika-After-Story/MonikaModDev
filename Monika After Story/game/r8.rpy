
# pre-r8 r8 code

default persistent._mas_r8_testing_enabled = False
# is r8 testing enabled. controls updater source URL

default persistent._mas_r8_testing_confirmed = False
# true if Monika has confirmed with player to leave r8 testing enabled

default persistent._mas_r8_need_to_confirm_testing = False
# true if player just enabled r8 testing and we need to confirm 

default persistent._mas_pm_tested_r8 = False
# true if the user has tested r8 (aka they are running r8 build)
#   NOTE: expected to be inaccurate if r6 restored

default persistent._mas_pm_enabled_r8_testing = False
# true if player ever enabled r8 testing and confimred with Monika

default persistent._mas_pm_first_declined_r8_testing = False
# true if the player said no to the r8 testing on first ask

default persistent._mas_pm_touched_r8_testing = False
# true if player touched the r8 checkbox at all


init 50 python in mas_r8_testing:
    import store
    import store.mas_updater as mas_updater
    from store import MASEventList, mas_rmallEVL, persistent, MASUpdaterDisplayable
    from store.mas_threading import MASAsyncWrapper

    ctx = store.mas_utils.IsolatedFlexProp()
    ctx.r8_checkbox_touched = False
    # set when the r8 checkbox has been touched

    def _onclick_r8_checkbox():
        """
        Called when the r8 checkbox is toggled in some way.
        this is AFTER the testing mode is enabled/disabled
        """
        ctx.r8_checkbox_touched = True
        persistent._mas_pm_touched_r8_testing = True

        # only confirm with user if they just enabled r8 testnig and 
        # they arent already confirmed for r8 testing
        persistent._mas_r8_need_to_confirm_testing = (
            persistent._mas_r8_testing_enabled and not persistent._mas_r8_testing_confirmed
        )


    def _on_mas_game_menu_end(scope):
        """
        Called when the game menu is closed
        """
        # NOTE: this is here to avoid having to reset midloopeval skip
        if persistent._mas_r8_need_to_confirm_testing:
            # should immediately talk to the player about this
            _push_r8_confirmation_event()

        elif ctx.r8_checkbox_touched and not persistent._mas_r8_testing_enabled:
            # user touched the checkbox, but testing is not enabled, assume they dont want to test anymore
            persistent._mas_r8_testing_confirmed = False
            _rm_r8_confirmation_event()

        # clear checkbox touch status
        ctx.r8_checkbox_touched = False


    def _push_r8_confirmation_event():
        """
        Pushes the r8 confirmation event if its not already there
        """
        MASEventList.push_if_not_has("mas_r8_testing", skipeval=True, notify=True)


    def _rm_r8_confirmation_event():
        """
        Removes the r8 confirmation event if its already there
        """
        MASEventList.cancel("mas_r8_testing")


    def __checkr8_update():
        """
        checks for an r8 update. Assumed to be triggered by user/Monika

        RETURNS:
            "update folder issue" - if cannot update because update folder
                failed to copy over
            "cannot update" - if some unknown issue with the updater
        """
        # presumed to be r8, but this also checks if update files set up
        mas_updater.force_r8 = True
        update_link = mas_updater.checkUpdate()

        if not update_link:
            if not persistent._mas_can_update:
                return R8_UPDATE_FOLDER_ISSUE
            return R8_UPDATE_CANNOT

        thread_result = list()
        MASUpdaterDisplayable._sendRequest(update_link, thread_result)
        mas_updater.force_r8 = False

        if len(thread_result) > 0:
            return thread_result.pop()

        return R8_UPDATE_UNKNOWN_ISSUE


    R8_UPDATE_UNKNOWN_ISSUE = "unknown issue"
    R8_UPDATE_FOLDER_ISSUE = "folder issue"
    R8_UPDATE_CANNOT = "cannot update"

    # r8 update checker
    R8_CHECKER = MASAsyncWrapper(__checkr8_update)


init 999 python in mas_r8_testing:
    import store
    from store.mas_reset import ch30_reset


    @ch30_reset()
    def need_to_confirm():
        """
        Pushes r8 testing event if we need to confirm r8 testing
        """
        if persistent._mas_r8_need_to_confirm_testing:
            _push_r8_confirmation_event()
        else:
            _rm_r8_confirmation_event()


init 5 python:
    # NOTE: this should never be unlocked unless the user clicks the R8 checbox
    #   and goes through this event at least once.
    addEvent(Event(
        persistent.event_database,
        eventlabel="mas_r8_testing",
        category=["mod"],
        prompt="Can we talk about updating to Renpy 8?"
    ))

label mas_r8_testing:

    # abort if not going to confirm anymore
    if not persistent._mas_r8_need_to_confirm_testing:
        return

    # start checking for an update if able
    python:
        if store.mas_r8_testing.R8_CHECKER.ready:
            store.mas_r8_testing.R8_CHECKER.start()
            checking_r8_update = True
        else:
            checking_r8_update = False

    # TODO: please consider low aff flows
    # NOTE: or maybe we just not allow checkobx when aff is too low???

    # TODO: show surprise, tell player about the r8 checkbox and r8 testing
    m 1eua "TODO: wow r8"
    if persistent._mas_pm_enabled_r8_testing:
        m 1eua "you enabled checkbox again i must reconfirm your intent and give you the opportunity to ask questions"
        # (pensive) I see you've enabled the chckbox again.
        # since you already know the deal, are you confirming to re-enable the testing build?
        # TODO: menu
    else:
        m 6wuo "[player]!"
        # (pensive) I see you've enabled the checkbox I added
        m "I explain what the checkbox is about"
        m "something about how ive been wroking on this for a while (if long playtime)"
        m "if short playtime, had a burst of inspo and worked really hard on something"
        m "mention still work in progress, but would be excited for player to help test"
        m "mention the downsides to testing, and possible risks"
        m "ask user if they would like to particpiate in r8 testing"

label mas_r8_testing_confirm_with_user:
    m "want to test r8?"
    menu:
        "I have questions":
            pass # go to the questions label and come back?
            jump mas_r8_testing_confirm_with_user
        "Yes":
            # TODO: confirm 2 times before enabling
            pass # sweet
        "No":
            pass # is ok


label mas_r8_testing_loop_start:

    if not store.mas_r8_testing.R8_CHECKER.done():
        m "i must wait..."
        jump mas_r8_testing_loop_start

    $ result = store.mas_r8_testing.R8_CHECKER.get()

    if result == MASUpdaterDisplayable.STATE_UNAVAILABLE:
        m "the r8 update is NOT available yet"
    else:
        m " uh smething else happen uh oh"

    # TODO:


    # TODO:
    # Case 1: user clicks checkbox for first time
    # Case 2: user asks Monika with intention to disable r8 (pre update)
    # Case 3: user asks monika if R8 update available
    # Case 4: user asks monika general question about R8
    # Case 5: user enables checkbox for subsequent time/or 
    #       after having confirmed before
    # Case 6: (FUTURE) user has questions about R8 update AFTER having
    #       installed test build


    return 

label mas_r8_testing_questions:
    m "time to answer questions"
    return
