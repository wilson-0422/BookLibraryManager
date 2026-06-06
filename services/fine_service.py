from models.fine import Fine


class FineService:
    @staticmethod
    def list_fines(status=None, member_id=None, page=1, per_page=20):
        return Fine.get_all(status=status, member_id=member_id, page=page, per_page=per_page)

    @staticmethod
    def get_fine(fine_id):
        return Fine.get_by_id(fine_id)

    @staticmethod
    def pay_fine(fine_id):
        Fine.pay(fine_id)

    @staticmethod
    def waive_fine(fine_id):
        Fine.waive(fine_id)

    @staticmethod
    def get_member_fines_total(member_id):
        return Fine.get_member_fines_total(member_id)

    @staticmethod
    def get_statistics():
        return Fine.get_statistics()